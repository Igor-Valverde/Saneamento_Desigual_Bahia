
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# CONFIGURAÇÕES
# --------------------------------------------------

ARQUIVO_BASE = Path("base_saneamento_bahia.csv")
PASTA_SAIDA = Path("resultados_analise")

PASTA_SAIDA.mkdir(exist_ok=True)

# --------------------------------------------------
# 1. CARREGAR E VALIDAR A BASE
# --------------------------------------------------

df = pd.read_csv(ARQUIVO_BASE)

colunas_necessarias = [
    "Município",
    "pct_sem_ligacao_rede",
    "pct_rede_geral_ou_pluvial",
    "pct_fossa_rudimentar",
]

faltantes = [
    coluna
    for coluna in colunas_necessarias
    if coluna not in df.columns
]

if faltantes:
    raise ValueError(
        f"Colunas necessárias ausentes na base: {faltantes}"
    )

if df["Município"].duplicated().any():
    raise ValueError("Existem municípios duplicados na base.")

if df[colunas_necessarias].isna().any().any():
    raise ValueError(
        "Existem valores ausentes nos indicadores utilizados."
    )

# --------------------------------------------------
# 2. DEFINIR OS INDICADORES DE DÉFICIT
# --------------------------------------------------

df["deficit_agua"] = df["pct_sem_ligacao_rede"]

# Mede a parcela sem atendimento por rede geral ou pluvial.
# Não significa ausência de toda forma de esgotamento.
df["sem_rede_geral_pluvial_esgoto"] = (
    100 - df["pct_rede_geral_ou_pluvial"]
)

df["deficit_fossa_rudimentar"] = (
    df["pct_fossa_rudimentar"]
)

indicadores = {
    "deficit_agua": "Déficit de ligação à rede de água",
    "sem_rede_geral_pluvial_esgoto":
        "Sem rede geral ou pluvial de esgoto",
    "deficit_fossa_rudimentar": "Uso de fossa rudimentar",
}

# --------------------------------------------------
# 3. PADRONIZAR OS INDICADORES (Z-SCORE)
# --------------------------------------------------

colunas_z = []

for coluna, descricao in indicadores.items():
    media = df[coluna].mean()
    desvio = df[coluna].std(ddof=0)

    if desvio == 0:
        raise ValueError(
            f"O indicador '{coluna}' não possui variação."
        )

    coluna_z = f"{coluna}_z"

    df[coluna_z] = (df[coluna] - media) / desvio
    colunas_z.append(coluna_z)

# --------------------------------------------------
# 4. CALCULAR O ÍNDICE EXPLORATÓRIO
# --------------------------------------------------

df["indice_deficit_saneamento"] = df[colunas_z].mean(axis=1)

df = df.sort_values(
    "indice_deficit_saneamento",
    ascending=False,
).reset_index(drop=True)

df.insert(0, "posicao_ranking", range(1, len(df) + 1))

# --------------------------------------------------
# 5. CRIAR UMA CLASSIFICAÇÃO EXPLORATÓRIA
# --------------------------------------------------

# --------------------------------------------------
# 5. CRIAR UMA CLASSIFICAÇÃO EXPLORATÓRIA
# --------------------------------------------------

n = len(df)

limite_10 = round(n * 0.10)
limite_25 = round(n * 0.25)
limite_50 = round(n * 0.50)

df["grupo_exploratorio"] = "50% menores índices"

df.loc[
    df["posicao_ranking"] <= limite_50,
    "grupo_exploratorio"
] = "25%–50% maiores índices"

df.loc[
    df["posicao_ranking"] <= limite_25,
    "grupo_exploratorio"
] = "10%–25% maiores índices"

df.loc[
    df["posicao_ranking"] <= limite_10,
    "grupo_exploratorio"
] = "10% maiores índices"

# --------------------------------------------------
# 6. EXIBIR OS RESULTADOS
# --------------------------------------------------

print("=" * 75)
print("ÍNDICE EXPLORATÓRIO DE DÉFICITS DE SANEAMENTO — BAHIA")
print("=" * 75)

print(f"\nMunicípios analisados: {len(df)}")
print("Peso de cada dimensão: 1/3")
print("Método de padronização: z-score")

print("\nMÉDIAS DOS INDICADORES ORIGINAIS")
for coluna, descricao in indicadores.items():
    print(f"{descricao}: {df[coluna].mean():.2f}%")

print("\n15 MUNICÍPIOS COM MAIOR ÍNDICE")
colunas_saida = [
    "posicao_ranking",
    "Município",
    "indice_deficit_saneamento",
    "deficit_agua",
    "sem_rede_geral_pluvial_esgoto",
    "deficit_fossa_rudimentar",
    "grupo_exploratorio",
]

print(
    df[colunas_saida].head(15).to_string(
        index=False,
        formatters={
            "indice_deficit_saneamento": "{:.3f}".format,
            "deficit_agua": "{:.2f}%".format,
            "sem_rede_geral_pluvial_esgoto": "{:.2f}%".format,
            "deficit_fossa_rudimentar": "{:.2f}%".format,
        },
    )
)

# --------------------------------------------------
# 7. EXPORTAR OS RESULTADOS
# --------------------------------------------------

arquivo_completo = PASTA_SAIDA / "indice_saneamento_completo.csv"
arquivo_ranking = PASTA_SAIDA / "ranking_deficit_saneamento.csv"

df.to_csv(
    arquivo_completo,
    index=False,
    encoding="utf-8-sig",
)

df[colunas_saida].to_csv(
    arquivo_ranking,
    index=False,
    encoding="utf-8-sig",
)

print("\nARQUIVOS EXPORTADOS")
print(arquivo_completo)
print(arquivo_ranking)

# --------------------------------------------------
# 8. GRÁFICO DOS 20 MAIORES ÍNDICES
# --------------------------------------------------

top20 = df.head(20).sort_values(
    "indice_deficit_saneamento",
    ascending=True,
)

plt.figure(figsize=(11, 8))

plt.barh(
    top20["Município"].str.replace(" - BA", "", regex=False),
    top20["indice_deficit_saneamento"],
)

plt.xlabel("Índice exploratório (média dos z-scores)")
plt.ylabel("Município")
plt.title(
    "20 municípios com maiores déficits combinados de saneamento\n"
    "Bahia — Censo 2022"
)

plt.grid(axis="x", alpha=0.25)
plt.tight_layout()

arquivo_grafico = PASTA_SAIDA / "top20_indice_saneamento.png"
plt.savefig(arquivo_grafico, dpi=160)
plt.close()

print(arquivo_grafico)

# --------------------------------------------------
# 9. GRÁFICO DA DISTRIBUIÇÃO DO ÍNDICE
# --------------------------------------------------

plt.figure(figsize=(9, 5))

plt.hist(
    df["indice_deficit_saneamento"],
    bins=25,
)

plt.axvline(
    df["indice_deficit_saneamento"].mean(),
    linestyle="--",
    label="Média do índice",
)

plt.xlabel("Índice exploratório (média dos z-scores)")
plt.ylabel("Número de municípios")
plt.title("Distribuição do índice exploratório — Bahia, 2022")
plt.legend()
plt.tight_layout()

arquivo_distribuicao = (
    PASTA_SAIDA / "distribuicao_indice_saneamento.png"
)

plt.savefig(arquivo_distribuicao, dpi=160)
plt.close()

print(arquivo_distribuicao)

print("\nÍndice calculado com sucesso!")
