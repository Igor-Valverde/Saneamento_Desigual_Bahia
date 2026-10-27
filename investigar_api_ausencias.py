
import pandas as pd
import requests

ARQUIVO = "dados_esgoto_bahia.csv"
URL_BASE = "https://apisidra.ibge.gov.br/values/"

testes = [
    ("Acajutiba - BA", "72114", "Rio, lago, córrego ou mar"),
    (
        "Érico Cardoso - BA",
        "72111",
        "Fossa séptica ou fossa filtro ligada à rede",
    ),
    ("Sítio do Mato - BA", "92858", "Vala"),
]

dados = pd.read_csv(
    ARQUIVO,
    dtype=str,
    keep_default_na=False
)

for municipio, codigo_categoria, categoria in testes:
    registro = dados[dados["Município"] == municipio]

    if registro.empty:
        print(f"\nMunicípio não encontrado: {municipio}")
        continue

    codigo_municipio = registro.iloc[0]["Município (Código)"]

    url = (
        f"{URL_BASE}t/6805/n6/{codigo_municipio}"
        f"/v/381/p/2022/c11558/{codigo_categoria}"
    )

    print("\n" + "=" * 65)
    print(f"Município: {municipio}")
    print(f"Categoria: {categoria}")
    print(f"Código municipal: {codigo_municipio}")

    resposta = requests.get(url, timeout=60)
    resposta.raise_for_status()

    resultado = resposta.json()

    if len(resultado) < 2:
        print("A API não retornou uma linha de dados.")
        print(resultado)
        continue

    # A API pode retornar os cabeçalhos como um dicionário.
    cabecalhos = resultado[0]
    linha = resultado[1]

    print("\nCabeçalhos recebidos:")
    print(cabecalhos)

    print("\nLinha recebida:")
    print(linha)

    if isinstance(linha, dict):
        print("\nValor bruto retornado pela API:")
        print(repr(linha.get("Valor")))
    else:
        print(
            "\nFormato inesperado: a linha de dados não é um dicionário."
        )
