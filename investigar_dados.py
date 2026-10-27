
import pandas as pd

dados = pd.read_csv(
    "teste_dados_ibge.csv",
    dtype=str
)

# A primeira linha contém os nomes descritivos das colunas.
# Vamos removê-la para trabalhar com os registros.
dados = dados.iloc[1:].copy()

# Converter a quantidade de domicílios para número.
dados["V"] = pd.to_numeric(dados["V"], errors="coerce")

print("CATEGORIAS DE ABASTECIMENTO DE ÁGUA")
print(
    dados[["D4C", "D4N"]]
    .drop_duplicates()
    .sort_values("D4C")
    .to_string(index=False)
)

print("\nTOTAL DE CATEGORIAS:", dados["D4C"].nunique())

print("\nEXEMPLOS DE MUNICÍPIOS DA BAHIA")
bahia = dados[dados["D1N"].str.endswith(" - BA", na=False)]

print(
    bahia[["D1C", "D1N", "D4N", "V"]]
    .head(15)
    .to_string(index=False)
)

print("\nMUNICÍPIOS DISTINTOS NA AMOSTRA DA BAHIA:")
print(bahia["D1C"].nunique())
