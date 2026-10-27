
import pandas as pd

ARQUIVO = "dados_esgoto_bahia.csv"

dados = pd.read_csv(
    ARQUIVO,
    dtype=str,
    keep_default_na=False
)

categorias = [
    "Rio, lago, córrego ou mar",
    "Fossa séptica ou fossa filtro ligada à rede",
    "Vala",
]

for categoria in categorias:
    parte = dados[
        dados["Tipo de esgotamento sanitário"] == categoria
    ].copy()

    valores_numericos = pd.to_numeric(
        parte["Valor"].str.strip(),
        errors="coerce"
    )

    ausentes = parte[valores_numericos.isna()]

    print("\n" + "=" * 70)
    print(f"CATEGORIA: {categoria}")
    print(f"Municípios consultados: {len(parte)}")
    print(f"Valores não numéricos: {len(ausentes)}")

    if ausentes.empty:
        print("Nenhum valor não numérico encontrado.")
    else:
        print("\nValores registrados no arquivo bruto:")
        print(
            ausentes[
                ["Município", "Valor"]
            ].to_string(index=False)
        )
