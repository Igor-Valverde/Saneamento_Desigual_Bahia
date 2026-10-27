from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# --------------------------------------------------
# CONFIGURAÇÃO E IDENTIDADE VISUAL
# --------------------------------------------------

st.set_page_config(
    page_title="Saneamento Desigual | Bahia",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)

PASTA_PROJETO = Path(__file__).resolve().parent
ARQUIVO_BASE = PASTA_PROJETO / "base_saneamento_bahia.csv"
ARQUIVO_INDICE = PASTA_PROJETO / "resultados_analise" / "indice_saneamento_completo.csv"

COR_PRINCIPAL = "#087E8B"
COR_SECUNDARIA = "#0B3954"
COR_DESTAQUE = "#44BBA4"
PALETA = ["#087E8B", "#44BBA4", "#0B3954", "#6C91BF", "#9BC1BC"]

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.8rem; padding-bottom: 2.5rem;}
    h1, h2, h3 {color: #0B3954;}
    [data-testid="stMetric"] {
        background: #F3F8F8;
        border: 1px solid #D9E7E7;
        padding: 16px 18px;
        border-radius: 12px;
    }
    [data-testid="stMetricLabel"] {color: #355B63;}
    div[data-testid="stSidebar"] {border-right: 1px solid #E1EBEB;}
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# CARREGAMENTO E PREPARAÇÃO DOS DADOS
# --------------------------------------------------

@st.cache_data
def carregar_dados():
    base = pd.read_csv(ARQUIVO_BASE)

    colunas_obrigatorias = [
        "Município",
        "pct_sem_ligacao_rede",
        "pct_rede_geral_ou_pluvial",
        "pct_fossa_rudimentar",
        "pct_sem_banheiro_sanitario",
        "pct_ligacao_uso_principal",
        "pct_ligacao_outra_fonte_principal",
        "pct_fossa_ligada_rede",
        "pct_fossa_nao_ligada_rede",
        "pct_vala",
        "pct_despejo_corpos_agua",
        "pct_outra_forma",
        "total_domicilios",
    ]
    faltantes = [col for col in colunas_obrigatorias if col not in base.columns]
    if faltantes:
        raise ValueError(
            "A base_saneamento_bahia.csv não contém as colunas esperadas: "
            + ", ".join(faltantes)
        )

    # Carrega as colunas do índice que existirem no arquivo.
    if ARQUIVO_INDICE.exists():
        indice = pd.read_csv(ARQUIVO_INDICE)
        colunas_desejadas = [
            "Município",
            "indice_deficit_saneamento",
            "posicao_ranking",
            "grupo_exploratorio",
            "deficit_agua",
            "sem_rede_geral_pluvial_esgoto",
            "deficit_fossa_rudimentar",
        ]
        colunas_disponiveis = [
            col for col in colunas_desejadas if col in indice.columns
        ]
        if "Município" in colunas_disponiveis:
            indice_reduzido = indice[colunas_disponiveis].drop_duplicates(
                subset=["Município"]
            )
            colunas_para_mesclar = [
                col for col in colunas_disponiveis
                if col != "Município" and col not in base.columns
            ]
            if colunas_para_mesclar:
                base = base.merge(
                    indice_reduzido[["Município"] + colunas_para_mesclar],
                    on="Município",
                    how="left",
                    validate="one_to_one",
                )

    # Garante que a tabela do ranking tenha os indicadores necessários,
    # mesmo se o CSV do índice não os trouxer com esses nomes.
    if "deficit_agua" not in base.columns:
        base["deficit_agua"] = base["pct_sem_ligacao_rede"]
    if "sem_rede_geral_pluvial_esgoto" not in base.columns:
        base["sem_rede_geral_pluvial_esgoto"] = (
            100 - base["pct_rede_geral_ou_pluvial"]
        )
    if "deficit_fossa_rudimentar" not in base.columns:
        base["deficit_fossa_rudimentar"] = base["pct_fossa_rudimentar"]

    # Se o índice existir, mas a posição/grupo estiverem ausentes,
    # calcula a posição a partir do índice e mantém o grupo como informativo.
    if "indice_deficit_saneamento" in base.columns:
        base = base.sort_values(
            "indice_deficit_saneamento", ascending=False, na_position="last"
        )
        if "posicao_ranking" not in base.columns:
            base["posicao_ranking"] = (
                base["indice_deficit_saneamento"].rank(
                    method="first", ascending=False
                ).astype("Int64")
            )
        if "grupo_exploratorio" not in base.columns:
            base["grupo_exploratorio"] = "Não classificado"

    return base


if not ARQUIVO_BASE.exists():
    st.error(
        "Arquivo **base_saneamento_bahia.csv** não encontrado. "
        "Coloque-o na mesma pasta do arquivo app.py."
    )
    st.stop()

try:
    df = carregar_dados()
except Exception as erro:
    st.error(f"Não foi possível carregar os dados: {erro}")
    st.stop()

if df.empty:
    st.error("A base de dados está vazia.")
    st.stop()


# --------------------------------------------------
# FUNÇÕES DE FORMATAÇÃO DOS GRÁFICOS
# --------------------------------------------------

def formatar_figura(fig, altura=None):
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Arial, sans-serif", size=13, color="#243B45"),
        title=dict(font=dict(size=19, color=COR_SECUNDARIA), x=0.01, xanchor="left"),
        margin=dict(l=20, r=25, t=70, b=35),
        paper_bgcolor="white",
        plot_bgcolor="white",
        hoverlabel=dict(bgcolor="white", font_size=13),
        legend_title_text="",
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#E8EEEE",
        zeroline=False,
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=False,
        zeroline=False,
        automargin=True,
    )
    if altura:
        fig.update_layout(height=altura)
    return fig


def grafico_barras_municipios(dados, coluna, titulo, rotulo_x, quantidade=15):
    recorte = dados.nlargest(quantidade, coluna).sort_values(coluna, ascending=True)
    fig = px.bar(
        recorte,
        x=coluna,
        y="Município",
        orientation="h",
        text=coluna,
        labels={coluna: rotulo_x, "Município": ""},
        title=titulo,
        color_discrete_sequence=[COR_PRINCIPAL],
        hover_data={coluna: ":.2f"},
    )
    fig.update_traces(
        texttemplate="%{x:.1f}%",
        textposition="outside",
        cliponaxis=False,
        marker_line_width=0,
    )
    fig.update_xaxes(title=rotulo_x, ticksuffix="%", rangemode="tozero")
    fig.update_layout(height=max(430, quantidade * 27), showlegend=False)
    return formatar_figura(fig)


def formatar_percentual(valor):
    if pd.isna(valor):
        return "Não disponível"
    return f"{valor:.2f}%".replace(".", ",")


# --------------------------------------------------
# CABEÇALHO E NAVEGAÇÃO
# --------------------------------------------------

st.title("💧 Saneamento Desigual")
st.caption(
    "Um retrato das desigualdades no acesso à água e ao esgotamento sanitário na Bahia"
)

with st.sidebar:
    st.title("Navegação")
    pagina = st.radio(
        "Escolha uma página",
        [
            "Visão geral",
            "Ranking de déficits",
            "Consultar município",
            "Metodologia",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Fonte principal: IBGE — Censo Demográfico 2022")
    st.caption("Unidade de análise: municípios da Bahia")


# --------------------------------------------------
# PÁGINA: VISÃO GERAL
# --------------------------------------------------

if pagina == "Visão geral":
    st.header("Panorama do saneamento")
    st.markdown(
        """
        Esta página apresenta um panorama das condições de abastecimento
        de água e esgotamento sanitário nos municípios baianos.

        **Como explorar:** escolha um indicador para comparar os municípios
        com maiores percentuais e veja como os resultados se distribuem
        pelo estado. Os indicadores representam dimensões diferentes e
        devem ser interpretados separadamente.
        """
    )

    st.info(
        "As médias desta página são médias simples dos percentuais municipais. "
        "Elas não equivalem ao percentual estadual ponderado pelo número de domicílios."
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Municípios analisados", f"{df['Município'].nunique():,}".replace(",", "."))
    col2.metric(
        "Média sem ligação à rede de água",
        formatar_percentual(df["pct_sem_ligacao_rede"].mean()),
    )
    col3.metric(
        "Média sem rede geral/pluvial de esgoto",
        formatar_percentual((100 - df["pct_rede_geral_ou_pluvial"]).mean()),
    )
    col4.metric(
        "Média com fossa rudimentar",
        formatar_percentual(df["pct_fossa_rudimentar"].mean()),
    )

    st.divider()
    st.subheader("Comparar os municípios")
    st.write(
        "Selecione um indicador. O gráfico destaca os 15 municípios com "
        "os maiores percentuais daquele indicador."
    )

    opcoes_indicadores = {
        "Domicílios sem ligação à rede de água": "pct_sem_ligacao_rede",
        "Domicílios sem atendimento por rede geral/pluvial de esgoto": "sem_rede_geral_pluvial_esgoto",
        "Domicílios com fossa rudimentar": "pct_fossa_rudimentar",
        "Domicílios sem banheiro ou sanitário": "pct_sem_banheiro_sanitario",
        "Domicílios com despejo em corpos d'água": "pct_despejo_corpos_agua",
    }
    escolha = st.selectbox("Indicador para comparação", list(opcoes_indicadores.keys()))
    coluna = opcoes_indicadores[escolha]

    dados_grafico = df.copy()
    if coluna not in dados_grafico.columns:
        if coluna == "sem_rede_geral_pluvial_esgoto":
            dados_grafico[coluna] = 100 - dados_grafico["pct_rede_geral_ou_pluvial"]
        else:
            st.error(f"O indicador selecionado não está disponível: {coluna}")
            st.stop()

    fig = grafico_barras_municipios(
        dados_grafico,
        coluna,
        f"15 municípios com maiores percentuais — {escolha.lower()}",
        "Domicílios (%)",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Como os percentuais se distribuem")
    st.write(
        "O histograma agrupa os municípios em faixas de percentual. "
        "Ele ajuda a perceber se os valores se concentram em níveis baixos, "
        "intermediários ou altos."
    )
    fig_hist = px.histogram(
        dados_grafico,
        x=coluna,
        nbins=25,
        labels={coluna: "Domicílios (%)", "count": "Número de municípios"},
        title=f"Distribuição municipal — {escolha}",
        color_discrete_sequence=[COR_DESTAQUE],
    )
    fig_hist.update_traces(marker_line_color="white", marker_line_width=1)
    fig_hist.update_xaxes(title="Domicílios (%)", ticksuffix="%")
    fig_hist.update_yaxes(title="Número de municípios")
    st.plotly_chart(formatar_figura(fig_hist, 390), use_container_width=True)


# --------------------------------------------------
# PÁGINA: RANKING DE DÉFICITS
# --------------------------------------------------

elif pagina == "Ranking de déficits":
    st.header("Ranking exploratório de déficits")
    st.markdown(
        """
        Esta página ordena os municípios de acordo com um índice exploratório
        que combina três dimensões: domicílios sem ligação à rede geral de água,
        domicílios sem atendimento por rede geral ou pluvial de esgoto e
        domicílios com fossa rudimentar.

        **Como explorar:** ajuste a quantidade de municípios para visualizar
        mais ou menos posições do ranking. Use a tabela para comparar os
        indicadores que compõem o índice.

        **Como interpretar:** um índice mais alto indica uma combinação
        relativamente mais desfavorável desses três indicadores. O índice
        é exploratório, usa pesos iguais e não é uma classificação oficial do IBGE.
        """
    )

    if "indice_deficit_saneamento" not in df.columns:
        st.warning(
            "O índice não foi encontrado. Execute construir_indice.py para "
            "gerar resultados_analise/indice_saneamento_completo.csv."
        )
        st.stop()

    ranking_completo = df.dropna(subset=["indice_deficit_saneamento"]).sort_values(
        "indice_deficit_saneamento", ascending=False
    )
    if ranking_completo.empty:
        st.warning("Não há valores válidos para construir o ranking.")
        st.stop()

    quantidade_maxima = len(ranking_completo)
    quantidade_inicial = min(20, quantidade_maxima)
    quantidade = st.slider(
        "Quantidade de municípios exibidos",
        min_value=min(10, quantidade_maxima),
        max_value=quantidade_maxima,
        value=quantidade_inicial,
        step=5 if quantidade_maxima >= 15 else 1,
    )
    ranking = ranking_completo.head(quantidade).copy()

    fig = px.bar(
        ranking.sort_values("indice_deficit_saneamento", ascending=True),
        x="indice_deficit_saneamento",
        y="Município",
        orientation="h",
        text="indice_deficit_saneamento",
        labels={
            "indice_deficit_saneamento": "Índice exploratório (média dos z-scores)",
            "Município": "",
        },
        title=f"{quantidade} municípios com maiores índices de déficit",
        color_discrete_sequence=[COR_PRINCIPAL],
        hover_data={
            "deficit_agua": ":.2f",
            "sem_rede_geral_pluvial_esgoto": ":.2f",
            "deficit_fossa_rudimentar": ":.2f",
            "indice_deficit_saneamento": ":.3f",
        },
    )
    fig.update_traces(
        texttemplate="%{x:.2f}",
        textposition="outside",
        cliponaxis=False,
    )
    fig.update_xaxes(title="Índice exploratório (sem unidade)")
    fig.update_layout(height=max(480, quantidade * 27), showlegend=False)
    st.plotly_chart(formatar_figura(fig), use_container_width=True)

    st.caption(
        "O índice é calculado pela padronização dos três indicadores por z-score "
        "e pela média simples dos valores padronizados. Valores maiores indicam "
        "resultados relativamente mais desfavoráveis dentro do conjunto analisado."
    )

    st.subheader("Tabela do ranking")
    st.write(
        "Os percentuais mostram as dimensões utilizadas na análise. "
        "A ausência de rede geral/pluvial não significa, por si só, ausência "
        "de qualquer solução de esgotamento sanitário."
    )

    colunas_tabela = [
        "posicao_ranking",
        "Município",
        "indice_deficit_saneamento",
        "deficit_agua",
        "sem_rede_geral_pluvial_esgoto",
        "deficit_fossa_rudimentar",
        "grupo_exploratorio",
    ]
    colunas_existentes = [col for col in colunas_tabela if col in ranking.columns]
    tabela = ranking[colunas_existentes].copy()

    configuracao_colunas = {
        "posicao_ranking": st.column_config.NumberColumn("Posição", format="%d"),
        "Município": st.column_config.TextColumn("Município"),
        "indice_deficit_saneamento": st.column_config.NumberColumn("Índice", format="%.3f"),
        "deficit_agua": st.column_config.NumberColumn("Sem ligação à rede de água", format="%.2f%%"),
        "sem_rede_geral_pluvial_esgoto": st.column_config.NumberColumn("Sem rede geral/pluvial de esgoto", format="%.2f%%"),
        "deficit_fossa_rudimentar": st.column_config.NumberColumn("Com fossa rudimentar", format="%.2f%%"),
        "grupo_exploratorio": st.column_config.TextColumn("Grupo exploratório"),
    }
    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
        column_config={
            coluna: configuracao_colunas[coluna]
            for coluna in colunas_existentes
            if coluna in configuracao_colunas
        },
    )

    csv = tabela.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Baixar tabela do ranking (CSV)",
        data=csv,
        file_name="ranking_deficit_saneamento_bahia.csv",
        mime="text/csv",
    )


# --------------------------------------------------
# PÁGINA: CONSULTA MUNICIPAL
# --------------------------------------------------

elif pagina == "Consultar município":
    st.header("Consultar município")
    st.markdown(
        """
        Consulte os dados de um município específico e veja seus indicadores
        de abastecimento de água e esgotamento sanitário.

        **Como explorar:** selecione um município no campo abaixo. Os cartões
        resumem indicadores principais; o gráfico e a tabela apresentam
        os percentuais das diferentes formas de abastecimento e destinação
        do esgoto. Os valores podem ajudar a contextualizar o município
        em relação ao panorama estadual.
        """
    )

    municipio = st.selectbox(
        "Selecione um município",
        options=sorted(df["Município"].dropna().unique()),
    )
    dados = df.loc[df["Município"] == municipio].iloc[0]

    st.subheader(municipio)
    a, b, c = st.columns(3)
    a.metric("Sem ligação à rede de água", formatar_percentual(dados["pct_sem_ligacao_rede"]))
    b.metric("Atendidos por rede geral/pluvial de esgoto", formatar_percentual(dados["pct_rede_geral_ou_pluvial"]))
    c.metric("Com fossa rudimentar", formatar_percentual(dados["pct_fossa_rudimentar"]))

    if "indice_deficit_saneamento" in df.columns and pd.notna(dados.get("indice_deficit_saneamento")):
        st.metric("Índice exploratório de déficit", f"{dados['indice_deficit_saneamento']:.3f}")

    indicadores_municipio = pd.DataFrame(
        {
            "Indicador": [
                "Ligação à rede de água como forma principal",
                "Ligação à rede de água, mas outra fonte principal",
                "Sem ligação à rede de água",
                "Rede geral ou pluvial de esgoto",
                "Fossa séptica/filtro ligada à rede",
                "Fossa séptica/filtro não ligada à rede",
                "Fossa rudimentar",
                "Vala",
                "Despejo em corpos d'água",
                "Outra forma de esgotamento",
                "Sem banheiro ou sanitário",
            ],
            "Percentual (%)": [
                dados["pct_ligacao_uso_principal"],
                dados["pct_ligacao_outra_fonte_principal"],
                dados["pct_sem_ligacao_rede"],
                dados["pct_rede_geral_ou_pluvial"],
                dados["pct_fossa_ligada_rede"],
                dados["pct_fossa_nao_ligada_rede"],
                dados["pct_fossa_rudimentar"],
                dados["pct_vala"],
                dados["pct_despejo_corpos_agua"],
                dados["pct_outra_forma"],
                dados["pct_sem_banheiro_sanitario"],
            ],
        }
    ).sort_values("Percentual (%)", ascending=True)

    st.subheader("Indicadores detalhados")
    st.write(
        "O gráfico compara os percentuais registrados para o município. "
        "Como cada categoria representa uma condição diferente, interprete "
        "cada barra pelo seu rótulo."
    )
    fig = px.bar(
        indicadores_municipio,
        x="Percentual (%)",
        y="Indicador",
        orientation="h",
        text="Percentual (%)",
        title=f"Indicadores de saneamento — {municipio}",
        labels={"Percentual (%)": "Domicílios (%)", "Indicador": ""},
        color_discrete_sequence=[COR_PRINCIPAL],
    )
    fig.update_traces(texttemplate="%{x:.1f}%", textposition="outside", cliponaxis=False)
    fig.update_xaxes(title="Domicílios (%)", ticksuffix="%", rangemode="tozero")
    fig.update_layout(height=570, showlegend=False)
    st.plotly_chart(formatar_figura(fig), use_container_width=True)

    st.dataframe(
        indicadores_municipio,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Indicador": st.column_config.TextColumn("Indicador"),
            "Percentual (%)": st.column_config.NumberColumn("Percentual dos domicílios", format="%.2f%%"),
        },
    )
    st.caption(
        "Total de domicílios considerados na base municipal: "
        f"{dados['total_domicilios']:,.0f}".replace(",", ".")
    )


# --------------------------------------------------
# PÁGINA: METODOLOGIA
# --------------------------------------------------

elif pagina == "Metodologia":
    st.header("Fontes e metodologia")
    st.markdown(
        """
        Esta página explica de onde vieram os dados, como os indicadores
        foram organizados e como interpretar o índice exploratório.
        Consulte-a para compreender as escolhas metodológicas e as
        limitações antes de tirar conclusões a partir dos gráficos.
        """
    )

    st.subheader("Fontes de dados")
    st.markdown(
        """
        **Fonte principal:** IBGE, Censo Demográfico 2022, por meio das tabelas
        SIDRA 6803 e 6805.

        - **Tabela 6803 — Abastecimento de água:** informa a existência de
          ligação à rede geral de distribuição e a forma principal de
          abastecimento dos domicílios.
        - **Tabela 6805 — Esgotamento sanitário:** apresenta os tipos de
          esgotamento sanitário utilizados nos domicílios particulares
          permanentes ocupados.
        """
    )
    st.markdown(
        "[Consultar tabela SIDRA 6803](https://sidra.ibge.gov.br/tabela/6803)  \n"
        "[Consultar tabela SIDRA 6805](https://sidra.ibge.gov.br/tabela/6805)"
    )

    st.subheader("Como o índice é construído")
    st.markdown(
        """
        O índice exploratório combina, com pesos iguais, três indicadores:

        1. Percentual de domicílios sem ligação à rede geral de água.
        2. Percentual de domicílios sem atendimento por rede geral ou pluvial
           de esgoto, calculado como 100% menos o percentual atendido por essa rede.
        3. Percentual de domicílios com fossa rudimentar.

        Cada indicador é padronizado por z-score, que expressa a distância
        em relação à média dos municípios analisados em unidades de
        desvio-padrão. Em seguida, os três z-scores são combinados por
        média simples. Um valor mais alto indica uma combinação relativamente
        mais desfavorável dos indicadores considerados.
        """
    )

    st.subheader("Limitações importantes")
    st.markdown(
        """
        - Não ter ligação à rede geral de água não significa necessariamente
          não ter acesso à água.
        - Não ser atendido por rede geral ou pluvial não significa ausência
          de toda forma de esgotamento sanitário.
        - A média dos percentuais municipais não equivale ao percentual
          estadual ponderado pelo número de domicílios.
        - O índice é exploratório e não representa uma classificação oficial do IBGE.
        - Correlações entre indicadores não demonstram causalidade.
        - Os resultados descrevem os dados do Censo Demográfico 2022 e não
          devem ser interpretados automaticamente como retrato da situação atual.
        """
    )


# --------------------------------------------------
# RODAPÉ
# --------------------------------------------------

st.divider()
st.caption(
    "Saneamento Desigual — análise municipal da Bahia | "
    "Dados do Censo Demográfico 2022 | Índice exploratório, não oficial"
)
