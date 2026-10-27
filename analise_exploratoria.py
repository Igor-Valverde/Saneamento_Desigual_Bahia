
import pandas as pd

ARQUIVO_BASE = "base_saneamento_bahia.csv"

df = pd.read_csv(ARQUIVO_BASE)

# Indicadores que serão analisados
indicadores = {
    "pct_sem_ligacao_rede": "Domicílios sem ligação à rede geral de água",
    "pct_rede_geral_ou_pluvial": "Domicílios atendidos por rede geral ou pluvial de esgoto",
    "pct_fossa_rudimentar": "Domicílios com fossa rudimentar",
    "pct_sem_banheiro_sanitario": "Domicílios sem banheiro ou sanitário",
}

print("=" * 70)
print("ANÁLISE EXPLORATÓRIA — SANEAMENTO DESIGUAL NA BAHIA")
print("=" * 70)

print(f"\nMunicípios analisados: {df['Município'].nunique()}")
print(f"Linhas da base: {len(df)}")

# Verificação dos indicadores
print("\n1. VERIFICAÇÃO DOS PERCENTUAIS")
for coluna, descricao in indicadores.items():
    fora_intervalo = df[
        (df[coluna] < 0) | (df[coluna] > 100)
    ]

    print(f"\n{descricao}")
    print(f"  Mínimo: {df[coluna].min():.2f}%")
    print(f"  Máximo: {df[coluna].max():.2f}%")
    print(f"  Média: {df[coluna].mean():.2f}%")
    print(f"  Mediana: {df[coluna].median():.2f}%")
    print(f"  Desvio-padrão: {df[coluna].std():.2f}")
    print(f"  Valores fora de 0% a 100%: {len(fora_intervalo)}")

# Municípios com maiores déficits de água
print("\n\n2. DEZ MAIORES PERCENTUAIS SEM LIGAÇÃO À REDE DE ÁGUA")
colunas_exibicao = [
    "Município",
    "pct_sem_ligacao_rede",
    "total_domicilios",
]

print(
    df.nlargest(10, "pct_sem_ligacao_rede")[colunas_exibicao]
    .to_string(index=False, formatters={
        "pct_sem_ligacao_rede": "{:.2f}%".format
    })
)

# Municípios com menores percentuais de rede de esgoto
print("\n\n3. DEZ MENORES PERCENTUAIS DE REDE GERAL OU PLUVIAL DE ESGOTO")
print(
    df.nsmallest(10, "pct_rede_geral_ou_pluvial")[[
        "Município",
        "pct_rede_geral_ou_pluvial",
        "total_domicilios",
    ]].to_string(index=False, formatters={
        "pct_rede_geral_ou_pluvial": "{:.2f}%".format
    })
)

# Municípios com maiores percentuais de fossa rudimentar
print("\n\n4. DEZ MAIORES PERCENTUAIS DE FOSSA RUDIMENTAR")
print(
    df.nlargest(10, "pct_fossa_rudimentar")[[
        "Município",
        "pct_fossa_rudimentar",
        "total_domicilios",
    ]].to_string(index=False, formatters={
        "pct_fossa_rudimentar": "{:.2f}%".format
    })
)

# Municípios com maiores percentuais sem banheiro ou sanitário
print("\n\n5. DEZ MAIORES PERCENTUAIS SEM BANHEIRO OU SANITÁRIO")
print(
    df.nlargest(10, "pct_sem_banheiro_sanitario")[[
        "Município",
        "pct_sem_banheiro_sanitario",
        "total_domicilios",
    ]].to_string(index=False, formatters={
        "pct_sem_banheiro_sanitario": "{:.2f}%".format
    })
)

# Verificação de duplicidade de municípios
duplicados = df[df["Município"].duplicated(keep=False)]

print("\n\n6. INTEGRIDADE DA BASE")
print(f"Municípios duplicados: {len(duplicados)}")
print(f"Valores ausentes em toda a base: {df.isna().sum().sum()}")

print("\nDiagnóstico concluído.")
