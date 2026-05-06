# POSTECH Tech Challenge Fase 1

**Aluno:** Robério da Cruz Sá Teles RM374030
**Curso:** POSTECH Data Analytics (DTAT)
**Case:** E-commerce Olist Relatório executivo para investidores

## Visão geral

Este repositório contém a análise do Brazilian E-Commerce Public Dataset by Olist
(aproximadamente 100 mil pedidos entre 2016 e 2018) com foco em transformar dados
transacionais em narrativa executiva sobre desempenho comercial, eficiência logística
e satisfação do cliente, culminando em recomendações acionáveis para investidores
e acionistas.

## Trilhas analíticas escolhidas

1. Crescimento e Receita evolução mensal de pedidos, receita, ticket médio,
   participação por categoria e região, top performers.
2. Logística e SLA lead time entre etapas, correlação entre atrasos e review_score,
   mapas de desempenho regional.
3. Satisfação do Cliente distribuição de review_score, drivers de satisfação
   e identificação de riscos de churn.

A síntese de Recomendações consolida insights das três trilhas.

## Estrutura do repositório

```
postech-tech-challenge-fase1/
├── data/
│   ├── raw/                ZIP do Kaggle versionado e CSVs descompactados
│   └── processed/          Datasets derivados (parquets) e CSVs de KPIs
├── notebooks/
│   ├── 01_eda_qualidade.ipynb
│   ├── 02_crescimento_receita.ipynb
│   ├── 03_logistica_sla.ipynb
│   ├── 04_satisfacao_cliente.ipynb
│   └── 05_recomendacoes.ipynb
├── src/
│   ├── data_loader.py      Carregamento e construção das tabelas mestras
│   ├── viz.py              Configuração visual padronizada
│   └── build_notebooks.py  Geração programática dos notebooks
├── reports/
│   ├── figures/            Gráficos exportados (PNG)
│   ├── relatorio_executivo.md
│   └── relatorio_executivo.pdf
├── scripts/
│   └── download_data.sh    Download via Kaggle CLI
├── requirements.txt
└── README.md
```

## Reprodutibilidade

### Pré-requisitos

* Python 3.11 ou superior
* Conta no Kaggle com kaggle.json em ~/.kaggle/ ou ZIP do dataset baixado manualmente

### Setup

```bash
git clone https://github.com/satelesroberio/fiap-tech-challenge.git
cd fiap-tech-challenge

python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Os 9 CSVs do dataset Olist já estão versionados em data/raw/, prontos
para uso. Como alternativa, é possível regerar do Kaggle com
bash scripts/download_data.sh, que requer ~/.kaggle/kaggle.json configurado.

### Execução

```bash
python src/build_notebooks.py
```

Esse comando gera e executa os 5 notebooks em sequência. As figuras ficam em
reports/figures/ e os datasets derivados em data/processed/.

## Entregáveis

* Repositório GitHub com todo o código e notebooks executados.
* Relatório executivo em PDF [reports/relatorio_executivo.pdf](reports/relatorio_executivo.pdf).
* Apresentação executiva [docs/apresentacao_executiva.pptx](docs/apresentacao_executiva.pptx).
* Vídeo executivo de até 5 minutos. Upload realizado na plataforma FIAP.

## Critérios atendidos

* Capacidade analítica EDA, métricas de negócio, RFM, regressão logística para
  drivers de satisfação, análise de coorte para retenção.
* Storytelling narrativa em três atos crescimento, operação e cliente,
  fechando com recomendações priorizadas e projeção de impacto.
* Governança dataset versionado por dicionário, notebooks reproduzíveis,
  tabelas mestras persistidas em parquet, pipeline programático.

## Licença

Dataset CC BY-NC-SA 4.0 (Olist via Kaggle).
Código MIT.
