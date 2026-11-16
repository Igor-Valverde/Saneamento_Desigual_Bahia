# 💧 Saneamento Desigual na Bahia

Painel interativo e análise exploratória sobre as desigualdades no acesso ao saneamento básico entre os municípios do estado da Bahia, desenvolvido com base nos microdados do **Censo Demográfico 2022 (IBGE)**.

Projeto acadêmico desenvolvido para a disciplina de **Programação de Sistemas Especialistas**.

---

## 📋 Sobre o Projeto

O acesso à água tratada e ao esgotamento sanitário adequado apresenta disparidades profundas entre os centros urbanos e os municípios do interior e do semiárido baiano. Este projeto integra dados oficiais do IBGE e aplica padronização estatística (*escore z*) para construir um **Índice Geral de Déficit de Saneamento**, permitindo identificar territórios prioritários e analisar correlações socioeconômicas.

### Fontes de Dados
* **IBGE — Censo Demográfico 2022:** Tabelas **6803** e **6805** (características dos domicílios particulares permanentes ocupados).
* **Chave Relacional:** Código municipal do IBGE de 7 dígitos (`cod_ibge`).

---

## 🖥️ Funcionalidades do Dashboard (`dashboard/app.py`)

O painel interativo foi construído em **Streamlit** e **Plotly**, dividido em 6 seções principais[cite: 3]:

1. **Visão Geral:**
   * Exibe o total de municípios analisados e o total de domicílios na Bahia[cite: 3].
   * Contrasta a **Média Municipal Simples** (onde cada município possui o mesmo peso) com a **Média Estadual Ponderada** pelo número de domicílios, evidenciando o impacto do déficit em cidades de menor porte[cite: 3].
2. **Rankings:**
   * Ordenação interativa (Top *N* configurável de 5 a 50 municípios) baseada em 5 indicadores[cite: 3]:
     * Índice Geral de Déficit de Saneamento[cite: 3];
     * Falta de ligação à rede geral de água (%)[cite: 3];
     * Ausência de rede geral ou pluvial de esgoto (%)[cite: 3];
     * Utilização de fossa rudimentar (%)[cite: 3];
     * Domicílios sem banheiro ou sanitário (%)[cite: 3].
3. **Consulta Municipal:**
   * Busca individualizada por município baiano, apresentando código IBGE, total de domicílios e percentuais locais de déficit de água e uso de fossa rudimentar[cite: 3].
4. **Comparação entre Municípios:**
   * Seleção múltipla para confronto direto de indicadores e índices entre diferentes cidades[cite: 3].
5. **Análise Socioeconômica:**
   * Gráfico de dispersão relacionando renda média mensal simulada e percentual de domicílios sem rede de água[cite: 3].
   * Inclui linhas de média estadual (quadrantes), linha de tendência estatística (regressão OLS), filtro dinâmico de criticidade e tabela com os 10 municípios mais vulneráveis[cite: 3].
6. **Metodologia:**
   * Documentação das fontes oficiais, fórmulas de padronização, limitações dos dados e créditos da equipe[cite: 3].

---

## 🧮 Metodologia Estatística

Para permitir a comparação justa entre indicadores com escalas distintas, o sistema calcula o **Índice Geral de Déficit de Saneamento** em três etapas:

1. **Cálculo do Déficit de Esgoto:**
   $$\text{deficit\_esgoto} = 100 - \text{pct\_rede\_geral\_ou\_pluvial}$$
  [cite: 3]

2. **Padronização por Escore Z (desvio padrão populacional, `ddof=0`):**
   $$Z_x = \frac{x - \mu}{\sigma}$$
   Aplicado sobre três variáveis críticas: `pct_sem_ligacao_rede`, `deficit_esgoto` e `pct_fossa_rudimentar`[cite: 3].

3. **Composição do Índice:**
   $$\text{indice\_saneamento} = \frac{Z_{\text{água}} + Z_{\text{esgoto}} + Z_{\text{fossa}}}{3}$$
  [cite: 3]
   *Valores positivos mais altos indicam maior vulnerabilidade sanitária combinada em relação à média estadual[cite: 3].*

---

## 📂 Estrutura de Pastas do Projeto

```text
projeto_saneamento_bahia_final/
├── analise/
│   └── construir_indice.py        # Script de tratamento e cálculo de indicadores
├── dados/
│   └── base_saneamento_bahia.csv  # Base integrada com dados do IBGE (Censo 2022)
├── dashboard/
│   └── app.py                     # Aplicação principal do painel em Streamlit
├── relatorio/
│   └── relatorio_academico.md     # Documentação e análise acadêmica detalhada
├── testes/
│   └── test_saneamento.py         # Testes automatizados de integridade dos dados
├── README.md                      # Documentação principal do repositório
└── requirements.txt               # Dependências Python do projeto