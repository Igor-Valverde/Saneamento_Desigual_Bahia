import requests
import json

url = "https://servicodados.ibge.gov.br/api/v3/agregados/6805/metadados"

print("Consultando os metadados da tabela de esgotamento sanitário...")

resposta = requests.get(url, timeout=30)
resposta.raise_for_status()

metadados = resposta.json()

with open(
    "metadados_tabela_6805.json",
    "w",
    encoding="utf-8"
) as arquivo:
    json.dump(
        metadados,
        arquivo,
        ensure_ascii=False,
        indent=4
    )

print("\nMetadados salvos em metadados_tabela_6805.json")

print("\nEstrutura encontrada:")
print(json.dumps(metadados, ensure_ascii=False, indent=2))