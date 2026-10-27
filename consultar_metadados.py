
import requests
import json

url = "https://servicodados.ibge.gov.br/api/v3/agregados/6803/metadados"

print("Consultando os metadados da tabela 6803...")

resposta = requests.get(url, timeout=30)
resposta.raise_for_status()

metadados = resposta.json()

with open(
    "metadados_tabela_6803.json",
    "w",
    encoding="utf-8"
) as arquivo:
    json.dump(
        metadados,
        arquivo,
        ensure_ascii=False,
        indent=4
    )

print("\nMetadados salvos em metadados_tabela_6803.json")

print("\nESTRUTURA DOS METADADOS:")
print(json.dumps(metadados, ensure_ascii=False, indent=2)[:12000])
