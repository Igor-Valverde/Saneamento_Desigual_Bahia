import requests
import pandas as pd

URL_BASE = "https://apisidra.ibge.gov.br/values/"

# Código da categoria: nome esperado
categorias = {
    "46292": "Total",
    "72110": "Rede geral ou pluvial",
    "72111": "Fossa séptica ou fossa filtro ligada à rede",
    "72112": "Fossa séptica ou fossa filtro não ligada à rede",
    "72113": "Fossa rudimentar ou buraco",
    "92858": "Vala",
    "72114": "Rio, lago, córrego ou mar",
    "72115": "Outra forma",
    "92861": "Não tinham banheiro nem sanitário",
}

dados_categorias = []

for codigo, nome_esperado in categorias.items():
    url = (
        f"{URL_BASE}"
        f"t/6805/n6/all/v/381/p/2022/c11558/{codigo}"
    )

    print(f"Consultando: {nome_esperado}...")

    resposta = requests.get(url, timeout=60)
    resposta.raise_for_status()

    dados_categoria = pd.DataFrame(resposta.json())

    # A primeira linha contém os nomes das colunas.
    dados_categoria.columns = dados_categoria.iloc[0]
    dados_categoria = dados_categoria.iloc[1:].reset_index(drop=True)

    # Conferir se a categoria recebida é a esperada.
    coluna_categoria = "Tipo de esgotamento sanitário"
    recebidas = set(dados_categoria[coluna_categoria].dropna())

    if nome_esperado not in recebidas:
        raise ValueError(
            f"Categoria inesperada para o código {codigo}. "
            f"Esperada: {nome_esperado}. "
            f"Recebida: {recebidas}"
        )

    dados_categorias.append(dados_categoria)

# Unir os resultados de todas as consultas.
dados = pd.concat(dados_categorias, ignore_index=True)

# Preservar o valor original para auditar os dados da fonte.
dados["Valor_original"] = dados["Valor"].astype("string").str.strip()

# O SIDRA usa "-" para representar zero absoluto.
# Converter apenas esse símbolo em zero antes da conversão numérica.
mascara_zero = dados["Valor_original"].eq("-")
dados.loc[mascara_zero, "Valor"] = "0"

# Converter valores numéricos sem transformar silenciosamente
# outros símbolos ou valores inesperados em ausências.
dados["Valor"] = pd.to_numeric(dados["Valor"], errors="coerce")

# Identificar valores que não foram convertidos.
mascara_invalida = dados["Valor"].isna()

if mascara_invalida.any():
    exemplos = dados.loc[
        mascara_invalida,
        ["Município", "Tipo de esgotamento sanitário", "Valor_original"]
    ].head(20)

    raise ValueError(
        "Existem valores ausentes ou não numéricos que precisam ser "
        "investigados antes de gerar os arquivos.\n"
        f"Quantidade de registros: {mascara_invalida.sum()}\n"
        f"Exemplos:\n{exemplos.to_string(index=False)}"
    )

# Selecionar os municípios da Bahia.
bahia = dados[
    dados["Município"].str.endswith(" - BA", na=False)
].copy()

# Conferir os resultados.
print("\nCategorias retornadas:")
print(
    dados["Tipo de esgotamento sanitário"]
    .drop_duplicates()
    .to_string(index=False)
)

print("\nTotal de registros no Brasil:", len(dados))
print("Municípios encontrados na Bahia:", bahia["Município"].nunique())
print("Hífens convertidos em zero:", int(mascara_zero.sum()))

print("\nAmostra dos dados da Bahia:")
print(
    bahia[
        ["Município", "Tipo de esgotamento sanitário", "Valor"]
    ].head(27).to_string(index=False)
)

# Salvar os arquivos brutos, mantendo também o valor original
# retornado pela API para permitir auditoria.
dados.to_csv(
    "dados_esgoto_brasil.csv",
    index=False,
    encoding="utf-8-sig"
)

bahia.to_csv(
    "dados_esgoto_bahia.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nArquivos gerados:")
print("- dados_esgoto_brasil.csv")
print("- dados_esgoto_bahia.csv")
