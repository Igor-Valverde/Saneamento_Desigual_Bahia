
import pandas as pd

arquivo = "dados_esgoto_bahia.csv"

dados = pd.read_csv(arquivo)

coluna_categoria = "Tipo de esgotamento sanitário"

# Separar o total e as categorias detalhadas.
totais = dados[
    dados[coluna_categoria] == "Total"
][["Município", "Valor"]].rename(
    columns={"Valor": "total_domicilios"}
)

detalhes = dados[
    dados[coluna_categoria] != "Total"
].copy()

# Somar as categorias detalhadas por município.
somas = detalhes.groupby("Município")["Valor"].sum().reset_index()
somas = somas.rename(columns={"Valor": "soma_categorias"})

# Comparar a soma com o total.
validacao = totais.merge(somas, on="Município", how="outer")

validacao["diferenca"] = (
    validacao["total_domicilios"] - validacao["soma_categorias"]
)

divergencias = validacao[
    validacao["diferenca"].abs() > 0.01
]

print("Municípios com total disponível:", len(totais))
print("Municípios com divergência na soma:", len(divergencias))

if divergencias.empty:
    print("\nTodas as categorias detalhadas somam o total de domicílios.")
else:
    print("\nAmostra das divergências:")
    print(divergencias.head(20).to_string(index=False))

print("\nMaiores diferenças absolutas:")
print(
    validacao.assign(
        diferenca_absoluta=validacao["diferenca"].abs()
    )
    .sort_values("diferenca_absoluta", ascending=False)
    .head(10)
    .to_string(index=False)
)
