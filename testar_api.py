import requests
import pandas as pd

url = (
    "https://apisidra.ibge.gov.br/values/"
    "t/6803/n6/all/v/381/p/2022/"
    "c1821/72129,72144,72145,72153"
)

print("Consultando as categorias de abastecimento de água...")

resposta = requests.get(url, timeout=30)
resposta.raise_for_status()

dados = pd.DataFrame(resposta.json())

# A primeira linha contém os nomes descritivos das colunas.
dados.columns = dados.iloc[0]
dados = dados.iloc[1:].reset_index(drop=True)

# Padronizar os dados.
dados["Valor"] = pd.to_numeric(dados["Valor"], errors="coerce")

coluna_categoria = (
    "Existência de ligação à rede geral de distribuição de água "
    "e principal forma de abastecimento de água"
)

# Selecionar os municípios da Bahia.
bahia = dados[
    dados["Município"].str.endswith(" - BA", na=False)
].copy()

print("\nQuantidade de registros no Brasil:", len(dados))
print("Municípios encontrados na Bahia:", bahia["Município"].nunique())

# Conferir as categorias recebidas.
categorias_esperadas = {
    "Total",
    "Possui ligação à rede geral e a utiliza como forma principal",
    "Possui ligação à rede geral, mas utiliza principalmente outra forma",
    "Não possui ligação com a rede geral",
}

categorias_recebidas = set(dados[coluna_categoria].dropna())
faltantes = categorias_esperadas - categorias_recebidas

if faltantes:
    print("\nATENÇÃO: categorias não encontradas:")
    for categoria in sorted(faltantes):
        print("-", categoria)

    raise ValueError(
        "A consulta não retornou todas as categorias necessárias."
    )

print("\nSucesso! Todas as categorias esperadas foram encontradas.")

# Salvar os dados brutos.
dados.to_csv(
    "dados_agua_brasil.csv",
    index=False,
    encoding="utf-8-sig"
)

bahia.to_csv(
    "dados_agua_bahia.csv",
    index=False,
    encoding="utf-8-sig"
)

# Organizar as categorias em colunas.
indicadores = bahia.pivot(
    index="Município",
    columns=coluna_categoria,
    values="Valor"
).reset_index()

# Renomear as colunas para facilitar os cálculos.
indicadores = indicadores.rename(columns={
    "Total": "total_domicilios",
    "Possui ligação à rede geral e a utiliza como forma principal":
        "ligacao_rede_uso_principal",
    "Possui ligação à rede geral, mas utiliza principalmente outra forma":
        "ligacao_rede_outra_fonte_principal",
    "Não possui ligação com a rede geral":
        "sem_ligacao_rede"
})

# Verificar se há dados ausentes ou totais iguais a zero.
colunas_numericas = [
    "total_domicilios",
    "ligacao_rede_uso_principal",
    "ligacao_rede_outra_fonte_principal",
    "sem_ligacao_rede"
]

if indicadores[colunas_numericas].isna().any().any():
    raise ValueError(
        "Existem valores ausentes nas categorias. "
        "Verifique os dados antes de calcular os percentuais."
    )

if (indicadores["total_domicilios"] <= 0).any():
    raise ValueError(
        "Existe município com total de domicílios menor ou igual a zero."
    )

# Calcular os percentuais em relação ao total de domicílios.
indicadores["pct_ligacao_uso_principal"] = (
    indicadores["ligacao_rede_uso_principal"]
    / indicadores["total_domicilios"] * 100
)

indicadores["pct_ligacao_outra_fonte_principal"] = (
    indicadores["ligacao_rede_outra_fonte_principal"]
    / indicadores["total_domicilios"] * 100
)

indicadores["pct_sem_ligacao_rede"] = (
    indicadores["sem_ligacao_rede"]
    / indicadores["total_domicilios"] * 100
)

# Ordenar do maior para o menor percentual sem ligação.
indicadores = indicadores.sort_values(
    "pct_sem_ligacao_rede",
    ascending=False
).reset_index(drop=True)

# Salvar a nova tabela de indicadores.
indicadores.to_csv(
    "indicadores_agua_bahia.csv",
    index=False,
    encoding="utf-8-sig"
)

# Mostrar uma amostra e os municípios com maior percentual sem ligação.
colunas_exibicao = [
    "Município",
    "total_domicilios",
    "pct_ligacao_uso_principal",
    "pct_ligacao_outra_fonte_principal",
    "pct_sem_ligacao_rede"
]

print("\nIndicadores calculados para os primeiros municípios:")
print(
    indicadores[colunas_exibicao]
    .head(10)
    .round(2)
    .to_string(index=False)
)

print("\nResumo da validação:")
print("Total de municípios com indicadores:", len(indicadores))
print(
    "Percentual médio sem ligação à rede:",
    round(indicadores["pct_sem_ligacao_rede"].mean(), 2), "%"
)
print(
    "Maior percentual sem ligação:",
    round(indicadores["pct_sem_ligacao_rede"].max(), 2), "%"
)
print(
    "Menor percentual sem ligação:",
    round(indicadores["pct_sem_ligacao_rede"].min(), 2), "%"
)

print("\nArquivos gerados:")
print("- dados_agua_brasil.csv")
print("- dados_agua_bahia.csv")
print("- indicadores_agua_bahia.csv")