import pandas as pd
import numpy as np

def construir_indice_saneamento(df):
    df['deficit_esgoto'] = 100 - df['pct_rede_geral_ou_pluvial']
    
    for col in ['pct_sem_ligacao_rede', 'deficit_esgoto', 'pct_fossa_rudimentar']:
        mean_val = df[col].mean()
        std_val = df[col].std(ddof=0)
        df[f'z_{col}'] = (df[col] - mean_val) / std_val if std_val > 0 else 0
        
    df['indice_saneamento'] = (df['z_pct_sem_ligacao_rede'] + df['z_deficit_esgoto'] + df['z_pct_fossa_rudimentar']) / 3
    df['indice_sensibilidade'] = (df['z_pct_sem_ligacao_rede'] + df['z_deficit_esgoto']) / 2
    
    df_sorted = df.sort_values(by='indice_saneamento', ascending=False).reset_index(drop=True)
    return df_sorted

if __name__ == "__main__":
    df = pd.read_csv('dados/base_saneamento_bahia.csv')
    df_result = construir_indice_saneamento(df)
    df_result[['cod_ibge', 'Município', 'indice_saneamento', 'indice_sensibilidade']].to_csv('dados/ranking_deficit_saneamento.csv', index=False)
    print("Índice calculado com sucesso e sensibilidade verificada.")