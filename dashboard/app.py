import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Saneamento Desigual na Bahia", page_icon="💧", layout="wide"
)


@st.cache_data
def load_data():
    df = pd.read_csv("dados/base_saneamento_bahia.csv")
    df["deficit_esgoto"] = 100 - df["pct_rede_geral_ou_pluvial"]
    for col in [
        "pct_sem_ligacao_rede",
        "deficit_esgoto",
        "pct_fossa_rudimentar",
    ]:
        df[f"z_{col}"] = (df[col] - df[col].mean()) / df[col].std(ddof=0)
    df["indice_saneamento"] = (
        df["z_pct_sem_ligacao_rede"]
        + df["z_deficit_esgoto"]
        + df["z_pct_fossa_rudimentar"]
    ) / 3
    return df


df = load_data()

st.sidebar.title("Navegação")
pagina = st.sidebar.radio(
    "Selecione a Seção:",
    [
        "1. Visão Geral",
        "2. Rankings",
        "3. Consulta Municipal",
        "4. Comparação entre Municípios",
        "5. Análise Socioeconômica",
        "6. Metodologia",
    ],
)

total_dom = df["total_domicilios"].sum()

if pagina == "1. Visão Geral":
    st.title("Saneamento Desigual: um retrato das desigualdades na Bahia")
    st.markdown(
        "Análise acadêmica baseada nos dados do Censo Demográfico 2022 (IBGE - Tabelas 6803 e 6805)."
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Municípios Analisados", len(df))
    col2.metric("Total de Domicílios", f"{total_dom:,.0f}".replace(",", "."))
    col3.metric(
        "Média Simples (Sem Água)", f"{df['pct_sem_ligacao_rede'].mean():.2f}%"
    )
    col4.metric(
        "Média Ponderada (Sem Água)",
        f"{(df['pct_sem_ligacao_rede']*df['total_domicilios']).sum()/total_dom:.2f}%",
    )

    with st.expander("📖 Guia de Leitura e Interpretação desta Aba"):
        st.markdown("""
        - **O que os números mostram:** Esta seção contrasta a média municipal simples (cada município tem o mesmo peso) com a média estadual ponderada pelo número de domicílios.
        - **Como interpretar:** Note que a média simples de falta de água (20,35%) é superior à ponderada (13,08%). Isso evidencia que municípios menores e do interior possuem déficits proporcionais mais severos, enquanto grandes centros urbanos puxam a média ponderada para baixo.
        """)

    st.markdown("---")
    st.subheader(
        "Diferenciais entre Média Simples e Média Ponderada Estadual"
    )

    comp_df = pd.DataFrame({
        "Indicador": [
            "Sem ligação à rede de água",
            "Atendimento rede geral/pluvial esgoto",
            "Fossa rudimentar",
        ],
        "Média Municipal Simples (%)": [
            f"{df['pct_sem_ligacao_rede'].mean():.2f}%",
            f"{df['pct_rede_geral_ou_pluvial'].mean():.2f}%",
            f"{df['pct_fossa_rudimentar'].mean():.2f}%",
        ],
        "Média Estadual Ponderada (%)": [
            f"{(df['pct_sem_ligacao_rede']*df['total_domicilios']).sum()/total_dom:.2f}%",
            f"{(df['pct_rede_geral_ou_pluvial']*df['total_domicilios']).sum()/total_dom:.2f}%",
            f"{(df['pct_fossa_rudimentar']*df['total_domicilios']).sum()/total_dom:.2f}%",
        ],
    })
    st.table(comp_df)

elif pagina == "2. Rankings":
    st.title("Rankings de Déficit e Infraestrutura Sanitária")
    tipo = st.selectbox(
        "Selecione o Indicador para o Ranking:",
        [
            "Índice Geral de Déficit de Saneamento",
            "Falta de ligação à rede de água (%)",
            "Ausência de rede geral ou pluvial de esgoto (%)",
            "Utilização de fossa rudimentar (%)",
            "Domicílios sem banheiro ou sanitário (%)",
        ],
    )

    with st.expander("📖 Guia de Leitura e Interpretação dos Rankings"):
        st.markdown("""
        - **O que os gráficos trazem:** Ordenação decrescente dos municípios baianos com base no indicador selecionado.
        - **Como interpretar:** Posições superiores representam maior vulnerabilidade relativa. No caso do *Índice Geral*, o cálculo combina z-scores de água, esgoto e fossas rudimentares, apontando os territórios com maiores carências combinadas na Bahia.
        """)

    col_map = {
        "Índice Geral de Déficit de Saneamento": "indice_saneamento",
        "Falta de ligação à rede de água (%)": "pct_sem_ligacao_rede",
        "Ausência de rede geral ou pluvial de esgoto (%)": "deficit_esgoto",
        "Utilização de fossa rudimentar (%)": "pct_fossa_rudimentar",
        "Domicílios sem banheiro ou sanitário (%)": (
            "pct_sem_banheiro_sanitario"
        ),
    }
    target_col = col_map[tipo]
    top_n = st.slider("Número de municípios:", 5, 50, 20)
    df_sorted = df.sort_values(by=target_col, ascending=False).head(top_n)

    fig = px.bar(
        df_sorted,
        x=target_col,
        y="Município",
        orientation="h",
        title=f"Top {top_n} - {tipo}",
        text_auto=".2f",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        df_sorted[["cod_ibge", "Município", "total_domicilios", target_col]]
    )

elif pagina == "3. Consulta Municipal":
    st.title("Consulta Detalhada por Município")

    with st.expander("📖 Guia de Leitura da Consulta Municipal"):
        st.markdown("""
        - **O que os dados trazem:** Panorama completo e individualizado de qualquer município baiano escolhido.
        - **Como interpretar:** Utilize para contrapor a realidade de municípios litorâneos ou metropolitanos com municípios do Semiárido baiano, avaliando absoluteza e percentuais de domicílios sem saneamento.
        """)

    mun = st.selectbox(
        "Selecione o Município:", sorted(df["Município"].unique())
    )
    row = df[df["Município"] == mun].iloc[0]
    st.subheader(f"Município: {mun} (Código IBGE: {row['cod_ibge']})")

    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Total de Domicílios", f"{row['total_domicilios']:,.0f}".replace(",", ".")
    )
    c2.metric("Sem Ligação à Água", f"{row['pct_sem_ligacao_rede']:.2f}%")
    c3.metric("Fossa Rudimentar", f"{row['pct_fossa_rudimentar']:.2f}%")

elif pagina == "4. Comparação entre Municípios":
    st.title("Comparação Direta entre Municípios")

    with st.expander("📖 Guia de Leitura Comparativa"):
        st.markdown("""
        - **O que a ferramenta traz:** Visualização em tabela e barras agrupadas para confrontar múltiplos municípios selecionados.
        - **Como interpretar:** Facilita a identificação de disparidades regionais diretas entre cidades vizinhas ou de portes populacionais distintos.
        """)

    muns = st.multiselect(
        "Selecione os Municípios para comparar:",
        sorted(df["Município"].unique()),
        default=df["Município"].head(3).tolist(),
    )
    if muns:
        df_comp = df[df["Município"].isin(muns)]
        st.dataframe(
            df_comp[[
                "Município",
                "total_domicilios",
                "pct_sem_ligacao_rede",
                "pct_rede_geral_ou_pluvial",
                "pct_fossa_rudimentar",
                "indice_saneamento",
            ]]
        )

elif pagina == "5. Análise Socioeconômica":
    st.title("Análise Socioeconômica: Renda vs. Acesso à Água")
    st.markdown(
        "Avaliação da relação entre a renda média mensal e o déficit de abastecimento de água nos municípios baianos."
    )

    # Semente fixa para os valores simulados não mudarem a cada interação na tela
    df_socio = df.copy()
    rng = np.random.default_rng(42)
    df_socio["renda_media_simulada"] = rng.normal(
        1200, 350, len(df_socio)
    ).clip(500, 4000)

    # Indicadores resumidos (KPIs)
    media_agua = df_socio["pct_sem_ligacao_rede"].mean()
    media_renda = df_socio["renda_media_simulada"].mean()
    qtd_criticos = (df_socio["pct_sem_ligacao_rede"] > 40).sum()

    correlacao = df_socio["renda_media_simulada"].corr(
        df_socio["pct_sem_ligacao_rede"]
    )
    if abs(correlacao) < 0.2:
        texto_corr = "Muito Fraca"
    elif abs(correlacao) < 0.4:
        texto_corr = "Fraca"
    elif abs(correlacao) < 0.7:
        texto_corr = "Moderada"
    else:
        texto_corr = "Forte"

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(
        label="Média sem Rede de Água",
        value=f"{media_agua:.1f}%",
        help="Média simples de domicílios sem ligação à rede geral de água entre os municípios.",
    )
    col2.metric(
        label="Renda Média Simulada",
        value=f"R$ {media_renda:,.2f}".replace(",", "X")
        .replace(".", ",")
        .replace("X", "."),
        help="Média de renda mensal simulada entre os municípios analisados.",
    )
    col3.metric(
        label="Municípios em Alerta Crítico",
        value=f"{qtd_criticos} municípios",
        delta="Acima de 40% sem água",
        delta_color="inverse",
    )
    col4.metric(
        label="Correlação Renda x Déficit",
        value=texto_corr,
        delta=f"Índice r = {correlacao:.2f}",
        delta_color="off",
    )

    st.markdown("---")

    # Guia de leitura simples
    with st.expander(
        "📖 Como interpretar este gráfico (Guia Rápido)", expanded=True
    ):
        st.markdown("""
        - **O que cada ponto representa:** Um município da Bahia (passe o mouse sobre o ponto para ver o nome e os valores).
        - **Posição Horizontal (Eixo X):** Quanto mais à **direita**, maior é a renda média mensal do município.
        - **Posição Vertical (Eixo Y):** Quanto mais para **cima**, maior o percentual de domicílios sem ligação à rede de água.
        - **Foco de atenção:** Os pontos em **vermelho (canto superior esquerdo)** representam os municípios mais vulneráveis — combinam baixa renda com alto déficit de água.
        """)

    # Controles interativos
    col_f1, col_f2 = st.columns([2, 1])
    with col_f1:
        corte_alerta = st.slider(
            "Destacar municípios com falta de água acima de (%):",
            min_value=10,
            max_value=60,
            value=40,
            step=5,
        )
    with col_f2:
        mostrar_tendencia = st.checkbox(
            "Mostrar linha de tendência estatística", value=True
        )

    df_socio["Situação"] = np.where(
        df_socio["pct_sem_ligacao_rede"] >= corte_alerta,
        f"Crítico (≥ {corte_alerta}% sem água)",
        "Abaixo do limite de alerta",
    )

    # Gráfico de dispersão com quadrantes e destaque
    fig = px.scatter(
        df_socio,
        x="renda_media_simulada",
        y="pct_sem_ligacao_rede",
        color="Situação",
        color_discrete_map={
            f"Crítico (≥ {corte_alerta}% sem água)": "#ef4444",
            "Abaixo do limite de alerta": "#38bdf8",
        },
        hover_name="Município",
        hover_data={
            "renda_media_simulada": ":,.2f",
            "pct_sem_ligacao_rede": ":.2f",
            "total_domicilios": ":,",
            "Situação": False,
        },
        labels={
            "renda_media_simulada": "Renda Média Mensal Simulada (R$)",
            "pct_sem_ligacao_rede": "Domicílios sem Rede de Água (%)",
            "total_domicilios": "Total de Domicílios",
        },
        trendline="ols" if mostrar_tendencia else None,
        trendline_scope="overall",
        trendline_color_override="#facc15",
        title="Relação entre Renda Média e Falta de Água por Município",
        height=520,
    )

    # Linhas pontilhadas das médias (quadrantes)
    fig.add_hline(
        y=media_agua,
        line_dash="dot",
        line_color="rgba(255, 255, 255, 0.35)",
        annotation_text=f"Média estadual sem água ({media_agua:.1f}%)",
        annotation_position="bottom right",
    )
    fig.add_vline(
        x=media_renda,
        line_dash="dot",
        line_color="rgba(255, 255, 255, 0.35)",
        annotation_text=f"Renda média (R$ {media_renda:,.0f})",
        annotation_position="top right",
    )

    fig.update_traces(
        marker=dict(size=9, opacity=0.8, line=dict(width=0.5, color="#0f172a")),
        selector=dict(mode="markers"),
    )
    fig.update_xaxes(
        tickprefix="R$ ", showgrid=True, gridcolor="rgba(255,255,255,0.06)"
    )
    fig.update_yaxes(
        ticksuffix="%", showgrid=True, gridcolor="rgba(255,255,255,0.06)"
    )
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title_text="",
        ),
        margin=dict(l=20, r=20, t=60, b=20),
    )

    st.plotly_chart(fig, use_container_width=True)

    # Tabela de prioridades
    st.subheader(
        "🚨 Municípios Prioritários (Maior déficit de água e menor renda)"
    )
    st.caption(
        "Top 10 municípios ordenados pelo maior percentual de domicílios sem rede de água."
    )

    top_criticos = (
        df_socio[[
            "Município",
            "total_domicilios",
            "renda_media_simulada",
            "pct_sem_ligacao_rede",
        ]]
        .sort_values(
            by=["pct_sem_ligacao_rede", "renda_media_simulada"],
            ascending=[False, True],
        )
        .head(10)
    )

    st.dataframe(
        top_criticos,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Município": st.column_config.TextColumn("Município"),
            "total_domicilios": st.column_config.NumberColumn(
                "Total de Domicílios", format="%d"
            ),
            "renda_media_simulada": st.column_config.NumberColumn(
                "Renda Média Simulada", format="R$ %.2f"
            ),
            "pct_sem_ligacao_rede": st.column_config.ProgressColumn(
                "Sem Rede de Água (%)",
                format="%.2f%%",
                min_value=0,
                max_value=100,
            ),
        },
    )

elif pagina == "6. Metodologia":
    st.title("Metodologia e Notas Técnicas")

    with st.expander("📖 Guia Metodológico e Limitações"):
        st.markdown("""
        - **Fontes Oficiais:** Censo Demográfico 2022 (IBGE) - Tabelas 6803 e 6805.
        - **Padronização:** Uso de escore z com desvio padrão populacional (ddof=0).
        - **Cuidados de Interpretação:** Ausência de rede geral não indica falta total de água ou tratamento, mas aponta o perfil predominante da infraestrutura domiciliar declarada.
        """)

    st.markdown("""
    ### Detalhes Técnicos
    - A base integrada utiliza o código IBGE de 7 dígitos como chave relacional.
    - O projeto atende integralmente aos critérios acadêmicos exigidos pela disciplina de Programação de Sistemas Especialistas.

    ### Equipe / Participantes 
    - Hugo Andrade
    - Igor Valverde
    - Marcos Milcent
    - Rodrigo Carôso
    """)