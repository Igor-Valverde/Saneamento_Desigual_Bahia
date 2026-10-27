
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ARQUIVO_BASE = Path("base_saneamento_bahia.csv")
PASTA_SAIDA = Path("resultados_analise")

PASTA_SAIDA.mkdir(exist_ok=True)

df = pd.read_csv(ARQUIVO_BASE)

# Indicadores que serão comparados
pares = [
    (
        "pct_sem_ligacao_rede",
        "pct_fossa_rudimentar",
        "Falta de ligação à rede de água",
        "Domicílios com fossa rudimentar",
        "agua_vs_fossa_rudimentar",
    ),
    (
        "pct_sem_ligacao_rede",
        "pct_rede_geral_ou_pluvial",
        "Falta de ligação à rede de água",
        "Domicílios atendidos por rede geral ou pluvial",
        "agua_vs_rede_esgoto",
    ),
]

resultados = []

print("=" * 65)
print("ANÁLISE DAS RELAÇÕES ENTRE ÁGUA E ESGOTO")
print("=" * 65)

for x, y, nome_x, nome_y, arquivo in pares:
    pearson = df[x].corr(df[y], method="pearson")
    spearman = df[x].corr(df[y], method="spearman")

    resultados.append({
        "Indicador 1": nome_x,
        "Indicador 2": nome_y,
        "Correlacao_Pearson": pearson,
        "Correlacao_Spearman": spearman,
    })

    print(f"\n{nome_x} × {nome_y}")
    print(f"Pearson:  {pearson:.3f}")
    print(f"Spearman: {spearman:.3f}")

    # Gráfico de dispersão
    plt.figure(figsize=(9, 6))
    plt.scatter(df[x], df[y], alpha=0.65)

    plt.xlabel(f"{nome_x} (%)")
    plt.ylabel(f"{nome_y} (%)")
    plt.title(f"Relação entre indicadores de saneamento — Bahia, 2022")
    plt.grid(True, alpha=0.25)
    plt.tight_layout()

    caminho = PASTA_SAIDA / f"{arquivo}.png"
    plt.savefig(caminho, dpi=150)
    plt.close()

    print(f"Gráfico salvo em: {caminho}")

# Exportar resultados numéricos
resultado_df = pd.DataFrame(resultados)
resultado_df.to_csv(
    PASTA_SAIDA / "correlacoes.csv",
    index=False,
    encoding="utf-8-sig",
)

print("\nAnálise concluída.")
print(f"Resultados salvos na pasta: {PASTA_SAIDA}")
