
import pandas as pd

ARQUIVO_AGUA = "indicadores_agua_bahia.csv"
ARQUIVO_ESGOTO = "indicadores_esgoto_bahia.csv"
ARQUIVO_SAIDA = "base_saneamento_bahia.csv"

COLUNA_MUNICIPIO = "Município"
COLUNA_TOTAL = "total_domicilios"

# Carregar os indicadores já calculados
agua = pd.read_csv(ARQUIVO_AGUA)
esgoto = pd.read_csv(ARQUIVO_ESGOTO)

# Conferir se cada município aparece apenas uma vez
for nome, base in [("água", agua), ("esgoto", esgoto)]:
    if base[COLUNA_MUNICIPIO].duplicated().any():
        raise ValueError(
            f"A base de {nome} possui municípios duplicados."
        )

# Conferir se ambas as bases têm os mesmos municípios
municipios_agua = set(agua[COLUNA_MUNICIPIO])
municipios_esgoto = set(esgoto[COLUNA_MUNICIPIO])

somente_agua = municipios_agua - municipios_esgoto
somente_esgoto = municipios_esgoto - municipios_agua

if somente_agua or somente_esgoto:
    raise ValueError(
        "As bases possuem municípios diferentes.\n"
        f"Somente na base de água: {sorted(somente_agua)}\n"
        f"Somente na base de esgoto: {sorted(somente_esgoto)}"
    )

# Comparar os totais de domicílios das duas fontes
comparacao_totais = agua[
    [COLUNA_MUNICIPIO, COLUNA_TOTAL]
].merge(
    esgoto[[COLUNA_MUNICIPIO, COLUNA_TOTAL]],
    on=COLUNA_MUNICIPIO,
    suffixes=("_agua", "_esgoto"),
    validate="one_to_one"
)

comparacao_totais["diferenca_total"] = (
    comparacao_totais[f"{COLUNA_TOTAL}_agua"]
    - comparacao_totais[f"{COLUNA_TOTAL}_esgoto"]
)

divergencias = comparacao_totais[
    comparacao_totais["diferenca_total"].abs() > 0.01
]

if not divergencias.empty:
    print("ATENÇÃO: os totais diferem entre as bases.")
    print(divergencias.head(20).to_string(index=False))
else:
    print("Os totais de domicílios coincidem nas duas bases.")

# Remover o total duplicado da base de esgoto
esgoto = esgoto.drop(columns=[COLUNA_TOTAL])

# Unificar os indicadores usando o município como chave
base = agua.merge(
    esgoto,
    on=COLUNA_MUNICIPIO,
    how="inner",
    validate="one_to_one"
)

# Ordenar os municípios
base = base.sort_values(
    COLUNA_MUNICIPIO
).reset_index(drop=True)

# Validar a base consolidada
if len(base) != 417:
    raise ValueError(
        f"Esperados 417 municípios, encontrados {len(base)}."
    )

if base[COLUNA_MUNICIPIO].duplicated().any():
    raise ValueError("A base consolidada possui municípios duplicados.")

# Salvar o resultado
base.to_csv(
    ARQUIVO_SAIDA,
    index=False,
    encoding="utf-8-sig"
)

print("\nBase de saneamento consolidada!")
print(f"Municípios: {base[COLUNA_MUNICIPIO].nunique()}")
print(f"Total de colunas: {len(base.columns)}")
print(f"Arquivo salvo: {ARQUIVO_SAIDA}")

print("\nAmostra da base consolidada:")
print(base.head().to_string(index=False))

print("\nValores ausentes por coluna:")
print(base.isna().sum().to_string())
