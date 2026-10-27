
import pandas as pd

# Arquivo de entrada e saída
ARQUIVO_ENTRADA = "dados_esgoto_bahia.csv"
ARQUIVO_SAIDA = "indicadores_esgoto_bahia.csv"

COLUNA_MUNICIPIO = "Município"
COLUNA_CATEGORIA = "Tipo de esgotamento sanitário"
COLUNA_VALOR = "Valor"

# Ler os dados brutos
dados = pd.read_csv(ARQUIVO_ENTRADA)

# Converter os valores para números
dados[COLUNA_VALOR] = pd.to_numeric(
    dados[COLUNA_VALOR],
    errors="raise"
)

# Conferir se cada município tem exatamente uma linha por categoria
duplicados = dados.duplicated(
    subset=[COLUNA_MUNICIPIO, COLUNA_CATEGORIA],
    keep=False
)

if duplicados.any():
    raise ValueError(
        "Existem categorias duplicadas para um ou mais municípios."
    )

# Separar o total de domicílios
totais = dados[
    dados[COLUNA_CATEGORIA] == "Total"
][[COLUNA_MUNICIPIO, COLUNA_VALOR]].copy()

totais = totais.rename(
    columns={COLUNA_VALOR: "total_domicilios"}
)

# Categorias que serão transformadas em colunas
categorias = {
    "Rede geral ou pluvial":
        "domicilios_rede_geral_ou_pluvial",

    "Fossa séptica ou fossa filtro ligada à rede":
        "domicilios_fossa_ligada_rede",

    "Fossa séptica ou fossa filtro não ligada à rede":
        "domicilios_fossa_nao_ligada_rede",

    "Fossa rudimentar ou buraco":
        "domicilios_fossa_rudimentar",

    "Vala":
        "domicilios_vala",

    "Rio, lago, córrego ou mar":
        "domicilios_despejo_corpos_agua",

    "Outra forma":
        "domicilios_outra_forma",

    "Não tinham banheiro nem sanitário":
        "domicilios_sem_banheiro_sanitario",
}

# Verificar se todas as categorias esperadas existem
categorias_encontradas = set(
    dados[COLUNA_CATEGORIA].unique()
)

categorias_esperadas = {"Total", *categorias.keys()}

if categorias_encontradas != categorias_esperadas:
    faltantes = categorias_esperadas - categorias_encontradas
    inesperadas = categorias_encontradas - categorias_esperadas

    raise ValueError(
        f"Categorias ausentes: {faltantes}. "
        f"Categorias inesperadas: {inesperadas}."
    )

# Transformar as categorias em colunas
detalhes = dados[
    dados[COLUNA_CATEGORIA].isin(categorias)
].copy()

detalhes["indicador"] = detalhes[COLUNA_CATEGORIA].map(
    categorias
)

indicadores = detalhes.pivot(
    index=COLUNA_MUNICIPIO,
    columns="indicador",
    values=COLUNA_VALOR
).reset_index()

indicadores.columns.name = None

# Unir as categorias ao total de domicílios
base = totais.merge(
    indicadores,
    on=COLUNA_MUNICIPIO,
    how="outer",
    validate="one_to_one",
    indicator=True
)

if not (base["_merge"] == "both").all():
    raise ValueError(
        "Existem municípios sem total ou sem categorias detalhadas."
    )

base = base.drop(columns="_merge")

# Conferir se as categorias detalhadas somam o total
colunas_categorias = list(categorias.values())

base["soma_categorias"] = base[colunas_categorias].sum(axis=1)

base["diferenca_total"] = (
    base["total_domicilios"] - base["soma_categorias"]
)

divergencias = base[
    base["diferenca_total"].abs() > 0.01
]

if not divergencias.empty:
    raise ValueError(
        f"Foram encontradas divergências em "
        f"{len(divergencias)} municípios."
    )

base = base.drop(columns=["soma_categorias", "diferenca_total"])

# Calcular os percentuais de cada categoria
for coluna in colunas_categorias:
    nome_percentual = coluna.replace(
        "domicilios_", "pct_"
    )

    base[nome_percentual] = (
        base[coluna] / base["total_domicilios"] * 100
    ).round(2)

# Ordenar alfabeticamente
base = base.sort_values(
    COLUNA_MUNICIPIO
).reset_index(drop=True)

# Salvar a base tratada
base.to_csv(
    ARQUIVO_SAIDA,
    index=False,
    encoding="utf-8-sig"
)

# Exibir um resumo
print("Indicadores de esgotamento sanitário calculados!")
print(f"Municípios: {base[COLUNA_MUNICIPIO].nunique()}")
print(f"Colunas geradas: {len(base.columns)}")
print(f"Arquivo salvo: {ARQUIVO_SAIDA}")

print("\nMaiores percentuais de domicílios com fossa rudimentar:")

print(
    base[
        [
            COLUNA_MUNICIPIO,
            "pct_fossa_rudimentar",
        ]
    ]
    .sort_values("pct_fossa_rudimentar", ascending=False)
    .head(10)
    .to_string(index=False)
)
