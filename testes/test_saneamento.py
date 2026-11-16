import pytest
import pandas as pd
import numpy as np

def test_total_municipios():
    df = pd.read_csv('dados/base_saneamento_bahia.csv')
    assert len(df) == 417, "A base deve conter exatamente 417 municípios da Bahia."

def test_cod_ibge():
    df = pd.read_csv('dados/base_saneamento_bahia.csv')
    assert 'cod_ibge' in df.columns, "A base integrada deve conter o código IBGE."
    assert df['cod_ibge'].nunique() == 417, "Os códigos IBGE devem ser únicos para cada município."

def test_percentuais_intervalo():
    df = pd.read_csv('dados/base_saneamento_bahia.csv')
    pct_cols = [c for c in df.columns if 'pct_' in c]
    for col in pct_cols:
        assert df[col].min() >= 0.0, f"Coluna {col} possui valores abaixo de 0."
        assert df[col].max() <= 100.0, f"Coluna {col} possui valores acima de 100."
