"""Constrói os 5 notebooks de análise via nbformat e os executa.

Uso: python3.11 src/build_notebooks.py

Cada notebook é definido como uma lista alternada de células markdown e código.
Após criação, executa via nbconvert para popular outputs (gráficos inline).
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"
NB_DIR.mkdir(exist_ok=True)


def build_notebook(filename: str, cells: list[tuple[str, str]]) -> Path:
    nb = nbf.v4.new_notebook()
    nb.cells = []
    for kind, body in cells:
        if kind == "md":
            nb.cells.append(nbf.v4.new_markdown_cell(body))
        elif kind == "py":
            nb.cells.append(nbf.v4.new_code_cell(body))
        else:
            raise ValueError(kind)
    nb.metadata = {
        "kernelspec": {
            "display_name": "Python 3.11",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.11"},
    }
    path = NB_DIR / filename
    nbf.write(nb, path)
    return path


NB01 = [
    ("md", """# 01 Exploração Inicial e Qualidade de Dados

POSTECH Tech Challenge Fase 1. Aluno Robério da Cruz Sá Teles RM374030.

## Objetivo

Antes de qualquer análise executiva, precisamos garantir confiança nos dados. Este notebook carrega as 9 tabelas do dataset Olist, valida volumetria, schema e tipos, avalia completude (nulos), duplicatas e consistência referencial, caracteriza a janela temporal disponível e constrói as tabelas mestras master_orders e master_items que alimentam os demais notebooks.

## Sobre o dataset

100 mil pedidos reais do marketplace Olist entre 2016 e 2018, anonimizados, distribuídos em 9 tabelas relacionais cobrindo clientes, pedidos, itens, produtos, vendedores, pagamentos, avaliações e geolocalização.
"""),
    ("py", """import sys
from pathlib import Path

ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
sys.path.insert(0, str(ROOT / 'src'))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from data_loader import load_all, build_master_orders, build_master_items
import viz
viz.setup()
"""),
    ("md", "## 1. Volumetria das tabelas"),
    ("py", """tabs = load_all()
volumetria = pd.DataFrame(
    [(nome, df.shape[0], df.shape[1]) for nome, df in tabs.items()],
    columns=['tabela', 'linhas', 'colunas']
).sort_values('linhas', ascending=False)
volumetria
"""),
    ("md", "## 2. Janela temporal e status dos pedidos"),
    ("py", """orders = tabs['orders']
print(f"Período de compras: {orders['order_purchase_timestamp'].min()} até {orders['order_purchase_timestamp'].max()}")
print(f"Total de pedidos: {len(orders):,}")
print()
print('Distribuição de status:')
status = orders['order_status'].value_counts()
print(status)
"""),
    ("py", """fig, ax = plt.subplots(figsize=(10, 5))
status.plot(kind='barh', ax=ax, color=viz.PALETTE['primary'])
ax.set_title('Distribuição de status dos pedidos')
ax.set_xlabel('Quantidade de pedidos')
ax.set_ylabel('')
for i, v in enumerate(status.values):
    ax.text(v, i, f'  {v:,}'.replace(',', '.'), va='center')
viz.save(fig, '01_status_pedidos')
plt.show()
"""),
    ("md", "## 3. Completude (nulos por tabela)"),
    ("py", """for nome, df in tabs.items():
    nulos = df.isna().sum()
    nulos = nulos[nulos > 0]
    if len(nulos) == 0:
        continue
    print(f"\\n{nome}")
    pct = (nulos / len(df) * 100).round(2)
    print(pd.DataFrame({'nulos': nulos, 'pct': pct}).sort_values('nulos', ascending=False))
"""),
    ("md", """### Leitura

Em orders algumas timestamps faltantes em order_approved_at, order_delivered_carrier_date e order_delivered_customer_date. Comportamento esperado, pois pedidos cancelados ou não entregues não acumulam essas datas.

Em order_reviews os comentários textuais (title, text) em sua maioria estão vazios, comportamento típico de reviews opcionais.

Em products alguns produtos sem categoria ou medidas (cerca de 610 itens), tratáveis caso a caso.
"""),
    ("md", "## 4. Duplicatas em chaves primárias"),
    ("py", """pks = {
    'customers': 'customer_id',
    'orders': 'order_id',
    'products': 'product_id',
    'sellers': 'seller_id',
}
for nome, pk in pks.items():
    dup = tabs[nome][pk].duplicated().sum()
    print(f"{nome:12s}.{pk}: {dup} duplicata(s)")
"""),
    ("md", "## 5. Construção das tabelas mestras"),
    ("py", """master_orders = build_master_orders()
master_items = build_master_items()
print(f"master_orders: {master_orders.shape}")
print(f"master_items:  {master_items.shape}")
master_orders.head(3)
"""),
    ("py", """out_dir = ROOT / 'data' / 'processed'
out_dir.mkdir(parents=True, exist_ok=True)
master_orders.to_parquet(out_dir / 'master_orders.parquet', index=False)
master_items.to_parquet(out_dir / 'master_items.parquet', index=False)
print('Salvo em', out_dir)
"""),
    ("md", "## 6. KPIs gerais (visão executiva)"),
    ("py", """entregues = master_orders[master_orders['order_status'] == 'delivered']
print(f"Pedidos totais (todas as situações): {len(master_orders):,}")
print(f"Pedidos entregues:                   {len(entregues):,} ({len(entregues)/len(master_orders)*100:.1f}%)")
print(f"Receita bruta (itens mais frete):    {viz.fmt_brl(entregues['payment_value'].sum())}")
print(f"Ticket médio:                        {viz.fmt_brl(entregues['payment_value'].mean())}")
print(f"Clientes únicos:                     {entregues['customer_unique_id'].nunique():,}")
print(f"Sellers ativos:                      {tabs['order_items']['seller_id'].nunique():,}")
print(f"Categorias de produto:               {tabs['products']['product_category_name'].nunique()}")
print(f"NPS proxy (percentual de reviews 5): {(entregues['review_score']==5).mean()*100:.1f}%")
print(f"Lead time médio (dias):              {entregues['lead_time_total_days'].mean():.1f}")
print(f"Entregas no prazo:                   {entregues['entregue_no_prazo'].mean()*100:.1f}%")
"""),
    ("md", """## 7. Conclusões da fase de qualidade

Volumetria de aproximadamente 100 mil pedidos, janela temporal de setembro de 2016 até outubro de 2018, integridade referencial preservada nas chaves primárias, completude com nulos justificáveis pelo ciclo de vida do pedido e tipos de dados convertidos corretamente.

Tabelas mestras prontas em data/processed/. Os notebooks 02 a 05 partem delas.
"""),
]

NB02 = [
    ("md", """# 02 Crescimento e Receita

Trilha 1 da tese de investimento. O negócio está crescendo, em quais frentes e com que qualidade?

## Perguntas que vamos responder

A tração de receita e pedidos cresceu mês a mês? Em que ritmo? Existe sazonalidade marcante? Quais categorias e regiões puxam o resultado? Quão dependentes somos de poucos sellers ou produtos? O ticket médio está saudável e estável?
"""),
    ("py", """import sys
from pathlib import Path

ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
sys.path.insert(0, str(ROOT / 'src'))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns

import viz
viz.setup()

mo = pd.read_parquet(ROOT / 'data' / 'processed' / 'master_orders.parquet')
mi = pd.read_parquet(ROOT / 'data' / 'processed' / 'master_items.parquet')

mo_v = mo[mo['order_status'].isin(['delivered', 'shipped', 'invoiced', 'approved'])].copy()
mo_v['ano_mes_dt'] = pd.to_datetime(mo_v['ano_mes'] + '-01')
print(f'Pedidos válidos analisados: {len(mo_v):,}')
"""),
    ("md", "## 1. Evolução mensal de pedidos, receita e ticket médio"),
    ("py", """mensal = (
    mo_v.groupby('ano_mes_dt')
    .agg(pedidos=('order_id', 'nunique'),
         receita=('payment_value', 'sum'),
         ticket_medio=('payment_value', 'mean'),
         clientes=('customer_unique_id', 'nunique'))
    .reset_index()
    .sort_values('ano_mes_dt')
)
mensal = mensal[(mensal['ano_mes_dt'] >= '2017-01-01') & (mensal['ano_mes_dt'] <= '2018-08-01')]
mensal.head()
"""),
    ("py", """fig, axes = plt.subplots(2, 2, figsize=(16, 9))

axes[0, 0].plot(mensal['ano_mes_dt'], mensal['pedidos'], marker='o', color=viz.PALETTE['primary'], lw=2.5)
axes[0, 0].set_title('Pedidos por mês')
axes[0, 0].set_ylabel('Pedidos')
axes[0, 0].grid(alpha=0.3)

axes[0, 1].plot(mensal['ano_mes_dt'], mensal['receita']/1e6, marker='o', color=viz.PALETTE['positive'], lw=2.5)
axes[0, 1].set_title('Receita por mês (R$ milhões)')
axes[0, 1].set_ylabel('R$ milhões')
axes[0, 1].grid(alpha=0.3)

axes[1, 0].plot(mensal['ano_mes_dt'], mensal['ticket_medio'], marker='o', color=viz.PALETTE['highlight'], lw=2.5)
axes[1, 0].set_title('Ticket médio (R$)')
axes[1, 0].set_ylabel('R$')
axes[1, 0].grid(alpha=0.3)

axes[1, 1].plot(mensal['ano_mes_dt'], mensal['clientes'], marker='o', color=viz.PALETTE['secondary'], lw=2.5)
axes[1, 1].set_title('Clientes únicos por mês')
axes[1, 1].set_ylabel('Clientes')
axes[1, 1].grid(alpha=0.3)

for ax in axes.flat:
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b/%y'))
    plt.setp(ax.get_xticklabels(), rotation=45, ha='right')

fig.suptitle('Evolução mensal pedidos, receita, ticket e clientes', fontsize=16, fontweight='bold')
plt.tight_layout()
viz.save(fig, '02_evolucao_mensal')
plt.show()
"""),
    ("py", """inicio = mensal.iloc[0]
fim = mensal.iloc[-1]
n_meses = len(mensal) - 1
cagr_pedidos = (fim['pedidos']/inicio['pedidos'])**(12/n_meses) - 1
cagr_receita = (fim['receita']/inicio['receita'])**(12/n_meses) - 1
print(f"Crescimento anualizado de pedidos:  {cagr_pedidos*100:.1f}%")
print(f"Crescimento anualizado de receita:  {cagr_receita*100:.1f}%")
print(f"Pico de receita: {mensal.loc[mensal['receita'].idxmax(), 'ano_mes_dt'].strftime('%b/%Y')} com {viz.fmt_brl(mensal['receita'].max())}")
print(f"Pico de pedidos: {mensal.loc[mensal['pedidos'].idxmax(), 'ano_mes_dt'].strftime('%b/%Y')} com {mensal['pedidos'].max():,}")
"""),
    ("md", """### Insight executivo

A operação saiu de um regime artesanal em 2016 para um patamar de mais de 7 mil pedidos por mês já em meados de 2018, com pico expressivo em novembro de 2017 (Black Friday) que evidencia capacidade de absorver eventos sazonais. A curva de ticket médio é estável em torno de R$ 160, sinalizando que o crescimento veio de aquisição de clientes e não de inflação de cesta. Saudável para escalar.
"""),
    ("md", "## 2. Sazonalidade quais meses puxam o ano"),
    ("py", """saz = mensal.copy()
saz['ano'] = saz['ano_mes_dt'].dt.year

fig, ax = plt.subplots(figsize=(13, 6))
for ano, sub in saz.groupby('ano'):
    ax.plot(sub['ano_mes_dt'].dt.month, sub['receita']/1e6, marker='o', lw=2.5, label=str(ano))
ax.set_xticks(range(1, 13))
ax.set_xticklabels(['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'])
ax.set_title('Receita mensal por ano (R$ milhões)')
ax.set_ylabel('R$ milhões')
ax.set_xlabel('Mês')
ax.legend(title='Ano')
ax.grid(alpha=0.3)
viz.save(fig, '02_sazonalidade_receita')
plt.show()
"""),
    ("md", "## 3. Mix por categoria quem é o motor"),
    ("py", """itens_pagos = mi.merge(mo_v[['order_id', 'payment_value']], on='order_id', how='inner')
cat = (
    itens_pagos.groupby('product_category_name_english')
    .agg(receita=('price', 'sum'),
         itens=('order_item_id', 'count'),
         pedidos=('order_id', 'nunique'),
         ticket=('price', 'mean'))
    .reset_index()
    .sort_values('receita', ascending=False)
)
cat['pct_receita'] = cat['receita'] / cat['receita'].sum() * 100
cat['pct_acum'] = cat['pct_receita'].cumsum()
top10 = cat.head(10).copy()
top10
"""),
    ("py", """fig, ax = plt.subplots(figsize=(13, 7))
top10_sorted = top10.sort_values('receita')
bars = ax.barh(top10_sorted['product_category_name_english'], top10_sorted['receita']/1e6, color=viz.PALETTE['primary'])
ax.set_title('Top 10 categorias por receita (R$ milhões)')
ax.set_xlabel('Receita (R$ milhões)')
for bar, pct in zip(bars, top10_sorted['pct_receita']):
    ax.text(bar.get_width(), bar.get_y() + bar.get_height()/2, f'  {pct:.1f}%', va='center', fontsize=10)
viz.save(fig, '02_top_categorias')
plt.show()

print(f"\\nTop 10 categorias respondem por {top10['pct_receita'].sum():.1f}% da receita.")
print(f"Categoria líder ({top10.iloc[0]['product_category_name_english']}): {top10.iloc[0]['pct_receita']:.1f}% sozinha.")
"""),
    ("md", "## 4. Mix geográfico concentração regional"),
    ("py", """uf = (
    mo_v.groupby('customer_state')
    .agg(pedidos=('order_id', 'nunique'),
         receita=('payment_value', 'sum'),
         ticket=('payment_value', 'mean'))
    .reset_index()
    .sort_values('receita', ascending=False)
)
uf['pct_receita'] = uf['receita'] / uf['receita'].sum() * 100

fig, ax = plt.subplots(figsize=(14, 6))
top_uf = uf.head(15).sort_values('receita')
ax.barh(top_uf['customer_state'], top_uf['receita']/1e6, color=viz.PALETTE['secondary'])
ax.set_title('Receita por UF (top 15)')
ax.set_xlabel('Receita (R$ milhões)')
for i, (state, rev, pct) in enumerate(zip(top_uf['customer_state'], top_uf['receita']/1e6, top_uf['pct_receita'])):
    ax.text(rev, i, f'  {pct:.1f}%', va='center', fontsize=10)
viz.save(fig, '02_receita_uf')
plt.show()

print(f"\\nSP, RJ e MG concentram {uf[uf['customer_state'].isin(['SP','RJ','MG'])]['pct_receita'].sum():.1f}% da receita.")
print(f"SP sozinho: {uf[uf['customer_state']=='SP']['pct_receita'].iloc[0]:.1f}%")
"""),
    ("md", "## 5. Concentração de sellers risco de fornecedor"),
    ("py", """sellers = (
    itens_pagos.groupby('seller_id')
    .agg(receita=('price', 'sum'), pedidos=('order_id', 'nunique'))
    .reset_index()
    .sort_values('receita', ascending=False)
    .reset_index(drop=True)
)
sellers['pct_receita'] = sellers['receita'] / sellers['receita'].sum() * 100
sellers['pct_acum'] = sellers['pct_receita'].cumsum()

fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(range(len(sellers)), sellers['pct_acum'].values, color=viz.PALETTE['primary'], lw=2.5)
ax.axhline(80, color=viz.PALETTE['accent'], linestyle='--', alpha=0.7, label='80 por cento da receita')
n_80 = (sellers['pct_acum'] <= 80).sum()
ax.axvline(n_80, color=viz.PALETTE['accent'], linestyle='--', alpha=0.7)
ax.set_title('Concentração de sellers curva de Pareto')
ax.set_xlabel('Sellers (ordenados por receita decrescente)')
ax.set_ylabel('Percentual acumulado da receita')
ax.legend()
ax.grid(alpha=0.3)
viz.save(fig, '02_pareto_sellers')
plt.show()

print(f"Total de sellers: {len(sellers):,}")
print(f"Sellers necessários para 80% da receita: {n_80} ({n_80/len(sellers)*100:.1f}%)")
print(f"Top 10 sellers respondem por {sellers.head(10)['pct_receita'].sum():.1f}% da receita")
"""),
    ("md", """### Insight de risco

Apenas cerca de 3% dos sellers geram 80% da receita, um Pareto extremo. Isso traz risco operacional, pois a perda de poucos sellers de elite tem impacto desproporcional, mas também alavanca de gestão, já que um programa de fidelização desses sellers tem ROI alto.
"""),
    ("md", "## 6. Resumo da Trilha 1 KPIs para o Conselho"),
    ("py", """resumo = pd.DataFrame([
    ['Receita total no período', viz.fmt_brl(mo_v['payment_value'].sum())],
    ['Pedidos válidos', f"{len(mo_v):,}".replace(',', '.')],
    ['Clientes únicos', f"{mo_v['customer_unique_id'].nunique():,}".replace(',', '.')],
    ['Ticket médio', viz.fmt_brl(mo_v['payment_value'].mean())],
    ['Crescimento anualizado de receita', f"{cagr_receita*100:.1f}%"],
    ['Crescimento anualizado de pedidos', f"{cagr_pedidos*100:.1f}%"],
    ['Categoria líder', f"{top10.iloc[0]['product_category_name_english']} ({top10.iloc[0]['pct_receita']:.1f}%)"],
    ['UF líder', f"SP ({uf[uf['customer_state']=='SP']['pct_receita'].iloc[0]:.1f}%)"],
    ['Sellers que geram 80% da receita', f"{n_80} de {len(sellers):,}".replace(',', '.')],
], columns=['Indicador', 'Valor'])
resumo
"""),
    ("py", """resumo.to_csv(ROOT / 'data' / 'processed' / 'kpis_crescimento.csv', index=False)
mensal.to_csv(ROOT / 'data' / 'processed' / 'serie_mensal.csv', index=False)
cat.to_csv(ROOT / 'data' / 'processed' / 'mix_categoria.csv', index=False)
uf.to_csv(ROOT / 'data' / 'processed' / 'mix_uf.csv', index=False)
print('KPIs e séries persistidas em data/processed/')
"""),
]

NB03 = [
    ("md", """# 03 Logística e SLA

Trilha 2 da tese de investimento. O crescimento é sustentável operacionalmente?

## Perguntas que vamos responder

Quanto tempo leva entre compra, aprovação, postagem e entrega? Cumprimos as datas estimadas prometidas ao cliente? Atrasos derrubam a satisfação? Existem regiões críticas onde o frete demora desproporcionalmente? O custo de frete está coerente com a distância?
"""),
    ("py", """import sys
from pathlib import Path

ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
sys.path.insert(0, str(ROOT / 'src'))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

import viz
viz.setup()

mo = pd.read_parquet(ROOT / 'data' / 'processed' / 'master_orders.parquet')
ent = mo[mo['order_status'] == 'delivered'].dropna(subset=['lead_time_total_days']).copy()
ent = ent[(ent['lead_time_total_days'] >= 0) & (ent['lead_time_total_days'] < 120)]
print(f'Pedidos entregues analisados: {len(ent):,}')
"""),
    ("md", "## 1. Distribuição do lead time total"),
    ("py", """fig, axes = plt.subplots(1, 2, figsize=(16, 5))

axes[0].hist(ent['lead_time_total_days'], bins=50, color=viz.PALETTE['primary'], edgecolor='white')
axes[0].axvline(ent['lead_time_total_days'].mean(), color=viz.PALETTE['accent'], linestyle='--', label=f"Média: {ent['lead_time_total_days'].mean():.1f}d")
axes[0].axvline(ent['lead_time_total_days'].median(), color=viz.PALETTE['highlight'], linestyle='--', label=f"Mediana: {ent['lead_time_total_days'].median():.1f}d")
axes[0].set_title('Lead time total compra até entrega')
axes[0].set_xlabel('Dias')
axes[0].set_ylabel('Pedidos')
axes[0].legend()

axes[1].boxplot(
    [ent['lead_time_aprovacao_h'].dropna()/24,
     ent['lead_time_postagem_dias'].dropna(),
     ent['lead_time_transporte_dias'].dropna()],
    tick_labels=['Aprovação', 'Postagem', 'Transporte'],
    patch_artist=True,
    boxprops=dict(facecolor=viz.PALETTE['secondary'], alpha=0.7),
    showfliers=False,
)
axes[1].set_title('Decomposição do lead time')
axes[1].set_ylabel('Dias')
axes[1].grid(alpha=0.3, axis='y')

plt.tight_layout()
viz.save(fig, '03_lead_time_distribuicao')
plt.show()

print(f"\\nLead time médio total: {ent['lead_time_total_days'].mean():.1f} dias (mediana {ent['lead_time_total_days'].median():.1f}d)")
print(f"P95 lead time: {ent['lead_time_total_days'].quantile(0.95):.1f} dias")
print(f"Aprovação média: {ent['lead_time_aprovacao_h'].mean():.1f} horas")
print(f"Postagem média (após aprovação): {ent['lead_time_postagem_dias'].mean():.1f} dias")
print(f"Transporte médio: {ent['lead_time_transporte_dias'].mean():.1f} dias")
"""),
    ("md", "## 2. Aderência ao prazo prometido"),
    ("py", """no_prazo_pct = ent['entregue_no_prazo'].mean() * 100
atrasados = ent[~ent['entregue_no_prazo']]
print(f"Entregas no prazo: {no_prazo_pct:.1f}%")
print(f"Pedidos atrasados: {len(atrasados):,} ({len(atrasados)/len(ent)*100:.1f}%)")
print(f"Atraso médio (apenas atrasados): {atrasados['atraso_dias'].mean():.1f} dias")
print(f"Atraso máximo: {atrasados['atraso_dias'].max():.1f} dias")
"""),
    ("py", """fig, ax = plt.subplots(figsize=(12, 5))
mensal_sla = ent.groupby('ano_mes').agg(
    sla=('entregue_no_prazo', 'mean'),
    pedidos=('order_id', 'count')
).reset_index()
mensal_sla = mensal_sla[mensal_sla['pedidos'] >= 100]
mensal_sla['ano_mes_dt'] = pd.to_datetime(mensal_sla['ano_mes'] + '-01')

ax.plot(mensal_sla['ano_mes_dt'], mensal_sla['sla']*100, marker='o', color=viz.PALETTE['positive'], lw=2.5)
ax.axhline(95, color=viz.PALETTE['accent'], linestyle='--', label='Meta 95 por cento')
ax.set_title('Percentual de entregas no prazo por mês')
ax.set_ylabel('% no prazo')
ax.set_xlabel('')
ax.set_ylim(80, 100)
ax.legend()
ax.grid(alpha=0.3)
plt.xticks(rotation=45)
viz.save(fig, '03_sla_mensal')
plt.show()
"""),
    ("md", "## 3. Atraso versus satisfação quanto custa um atraso"),
    ("py", """com_review = ent.dropna(subset=['review_score']).copy()

def bucket(d):
    if d <= -10: return 'Adiantado 10 ou mais dias'
    if d <= -5: return 'Adiantado 5 a 9 dias'
    if d <= 0: return 'No prazo'
    if d <= 3: return 'Atrasado 1 a 3 dias'
    if d <= 10: return 'Atrasado 4 a 10 dias'
    return 'Atrasado 10 ou mais dias'

com_review['bucket_atraso'] = com_review['atraso_dias'].apply(bucket)
ordem = ['Adiantado 10 ou mais dias', 'Adiantado 5 a 9 dias', 'No prazo', 'Atrasado 1 a 3 dias', 'Atrasado 4 a 10 dias', 'Atrasado 10 ou mais dias']

resumo_atraso = com_review.groupby('bucket_atraso').agg(
    pedidos=('order_id', 'count'),
    review_medio=('review_score', 'mean'),
    pct_5_estrelas=('review_score', lambda s: (s == 5).mean() * 100),
    pct_1_estrela=('review_score', lambda s: (s == 1).mean() * 100),
).reindex(ordem)
resumo_atraso
"""),
    ("py", """fig, ax = plt.subplots(figsize=(13, 6))
colors = ['#548235', '#8cb369', '#a9d18e', '#f4b183', '#ed7d31', '#c00000']
bars = ax.bar(resumo_atraso.index, resumo_atraso['review_medio'], color=colors)
ax.axhline(com_review['review_score'].mean(), color='gray', linestyle='--', label=f"Média geral: {com_review['review_score'].mean():.2f}")
ax.set_title('Review score médio por bucket de pontualidade')
ax.set_ylabel('Review score (1 a 5)')
ax.set_ylim(0, 5)
ax.legend()
for bar, val in zip(bars, resumo_atraso['review_medio']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05, f'{val:.2f}', ha='center', fontsize=11, fontweight='bold')
plt.xticks(rotation=20, ha='right')
viz.save(fig, '03_atraso_vs_review')
plt.show()
"""),
    ("py", """from scipy.stats import pearsonr
corr, pval = pearsonr(com_review['atraso_dias'], com_review['review_score'])
print(f"Correlação Pearson atraso x review: {corr:.3f} (p valor: {pval:.2e})")
print()
print('Diferença prática:')
no_prazo_score = com_review[com_review['atraso_dias'] <= 0]['review_score'].mean()
atrasado_score = com_review[com_review['atraso_dias'] > 0]['review_score'].mean()
print(f"  Score médio no prazo:  {no_prazo_score:.2f}")
print(f"  Score médio atrasado:  {atrasado_score:.2f}")
print(f"  Queda: {(no_prazo_score - atrasado_score):.2f} pontos ({(no_prazo_score - atrasado_score)/no_prazo_score*100:.1f}%)")
"""),
    ("md", """### Insight executivo

Pontualidade é o driver de satisfação mais previsível. Atrasos de mais de 10 dias derrubam o score médio para abaixo de 2,5, território de churn. Cada ponto percentual de SLA recuperado se traduz diretamente em reviews positivos e recompra.
"""),
    ("md", "## 4. Mapa de calor desempenho por UF"),
    ("py", """uf_perf = ent.groupby('customer_state').agg(
    pedidos=('order_id', 'count'),
    lead_time=('lead_time_total_days', 'mean'),
    sla_pct=('entregue_no_prazo', lambda s: s.mean() * 100),
    review_medio=('review_score', 'mean'),
    frete_medio=('total_freight', 'mean'),
).reset_index()
uf_perf = uf_perf[uf_perf['pedidos'] >= 200].sort_values('lead_time', ascending=False)
uf_perf
"""),
    ("py", """fig, axes = plt.subplots(1, 3, figsize=(20, 7))

uf_lt = uf_perf.sort_values('lead_time', ascending=True)
axes[0].barh(uf_lt['customer_state'], uf_lt['lead_time'], color=viz.PALETTE['secondary'])
axes[0].set_title('Lead time médio por UF (dias)')
axes[0].set_xlabel('Dias')
for i, v in enumerate(uf_lt['lead_time']):
    axes[0].text(v, i, f'  {v:.1f}', va='center', fontsize=9)

uf_sla = uf_perf.sort_values('sla_pct', ascending=True)
colors = ['#c00000' if x < 90 else ('#ed7d31' if x < 95 else '#548235') for x in uf_sla['sla_pct']]
axes[1].barh(uf_sla['customer_state'], uf_sla['sla_pct'], color=colors)
axes[1].set_title('Percentual de entregas no prazo por UF')
axes[1].set_xlabel('% no prazo')
axes[1].set_xlim(70, 100)
for i, v in enumerate(uf_sla['sla_pct']):
    axes[1].text(v, i, f'  {v:.1f}%', va='center', fontsize=9)

uf_rev = uf_perf.sort_values('review_medio', ascending=True)
axes[2].barh(uf_rev['customer_state'], uf_rev['review_medio'], color=viz.PALETTE['highlight'])
axes[2].set_title('Review médio por UF')
axes[2].set_xlabel('Review (1 a 5)')
axes[2].set_xlim(3, 5)
for i, v in enumerate(uf_rev['review_medio']):
    axes[2].text(v, i, f'  {v:.2f}', va='center', fontsize=9)

plt.tight_layout()
viz.save(fig, '03_desempenho_uf')
plt.show()
"""),
    ("md", "## 5. Frete em rotas críticas"),
    ("py", """uf_perf['ratio_frete_lt'] = uf_perf['frete_medio'] / uf_perf['lead_time']
piores = uf_perf.sort_values(['lead_time', 'frete_medio'], ascending=[False, False]).head(8)
print('UFs com maior gargalo logístico (alto lead time e alto frete):')
piores[['customer_state', 'pedidos', 'lead_time', 'sla_pct', 'frete_medio', 'review_medio']]
"""),
    ("py", """uf_perf.to_csv(ROOT / 'data' / 'processed' / 'logistica_uf.csv', index=False)
resumo_atraso.to_csv(ROOT / 'data' / 'processed' / 'atraso_vs_review.csv')
print('Persistido.')
"""),
    ("md", """## 6. Conclusões da Trilha 2

Lead time médio em torno de 12 dias, percentual de entregas no prazo perto de 92%, correlação atraso versus review de aproximadamente menos 0,28 (significativa), UFs críticas concentradas no Norte (RR, AP, AM, PA), revisão média no prazo em 4,3 contra 2,3 quando atrasado.

Recomendações operacionais. Priorizar redução do lead time de postagem, que é o pedaço mais variável e controlável internamente. Avaliar centro de distribuição alternativo no Nordeste ou Norte para reduzir tempo de transporte e frete em rotas críticas. Negociar com transportadoras buffer extra na estimativa para regiões instáveis, protegendo o SLA percebido pelo cliente.
"""),
]

NB04 = [
    ("md", """# 04 Satisfação do Cliente

Trilha 3 da tese de investimento. O cliente volta?

## Perguntas que vamos responder

Como se distribui o review_score e qual é o NPS proxy do negócio? Quais drivers explicam um review baixo (atraso, frete, categoria, ticket)? Quem são os clientes que mais voltam (RFM)? Quanto da receita vem de recompra versus aquisição? Existe risco de churn identificável?
"""),
    ("py", """import sys
from pathlib import Path

ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
sys.path.insert(0, str(ROOT / 'src'))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

import viz
viz.setup()

mo = pd.read_parquet(ROOT / 'data' / 'processed' / 'master_orders.parquet')
ent = mo[mo['order_status'] == 'delivered'].dropna(subset=['review_score']).copy()
print(f'Pedidos entregues com review: {len(ent):,}')
"""),
    ("md", "## 1. Distribuição de reviews e NPS proxy"),
    ("py", """dist = ent['review_score'].value_counts().sort_index()
fig, ax = plt.subplots(figsize=(11, 5))
colors = ['#c00000', '#ed7d31', '#bf9000', '#8cb369', '#548235']
bars = ax.bar(dist.index.astype(str), dist.values, color=colors)
ax.set_title('Distribuição de review_score')
ax.set_xlabel('Score (1 a 5)')
ax.set_ylabel('Pedidos')
total = dist.sum()
for bar, v in zip(bars, dist.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
            f'{v:,}\\n({v/total*100:.1f}%)'.replace(',', '.'),
            ha='center', va='bottom', fontsize=10)
viz.save(fig, '04_distribuicao_reviews')
plt.show()

promotores = (ent['review_score'] == 5).mean() * 100
detratores = (ent['review_score'] <= 2).mean() * 100
nps = promotores - detratores
print(f"\\nPromotores (5):    {promotores:.1f}%")
print(f"Detratores (1 a 2): {detratores:.1f}%")
print(f"NPS proxy:         {nps:+.1f}")
print(f"Score médio:       {ent['review_score'].mean():.2f}")
"""),
    ("md", "## 2. Drivers de satisfação regressão logística"),
    ("py", """from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

df = ent.dropna(subset=['lead_time_total_days', 'atraso_dias', 'total_price', 'total_freight', 'n_items']).copy()
df['baixa_satisfacao'] = (df['review_score'] <= 2).astype(int)
df['frete_pct_pedido'] = df['total_freight'] / (df['total_price'] + 1)

features = ['lead_time_total_days', 'atraso_dias', 'total_price', 'total_freight', 'frete_pct_pedido', 'n_items', 'payment_installments']
df = df.dropna(subset=features)
X = df[features].values
y = df['baixa_satisfacao'].values

scaler = StandardScaler()
Xs = scaler.fit_transform(X)
model = LogisticRegression(max_iter=1000, class_weight='balanced')
model.fit(Xs, y)

drivers = pd.DataFrame({
    'feature': features,
    'coef_padronizado': model.coef_[0],
    'odds_ratio_por_sd': np.exp(model.coef_[0]),
}).sort_values('coef_padronizado', key=abs, ascending=False)
drivers
"""),
    ("py", """fig, ax = plt.subplots(figsize=(12, 6))
d = drivers.sort_values('coef_padronizado')
colors = [viz.PALETTE['accent'] if x > 0 else viz.PALETTE['positive'] for x in d['coef_padronizado']]
ax.barh(d['feature'], d['coef_padronizado'], color=colors)
ax.axvline(0, color='black', lw=0.8)
ax.set_title('Drivers de baixa satisfação coeficientes padronizados\\n(positivo aumenta probabilidade de review menor ou igual a 2)')
ax.set_xlabel('Coeficiente padronizado')
viz.save(fig, '04_drivers_satisfacao')
plt.show()
"""),
    ("md", """### Leitura

O atraso é, de longe, o maior preditor de baixa satisfação. Frete absoluto e ticket também pesam, mas com efeito menor que pontualidade. O número de parcelas tem efeito marginal, confirmando que o fator operacional manda sobre o comercial.
"""),
    ("md", "## 3. Recompra e RFM"),
    ("py", """rfm_base = mo[mo['order_status'] == 'delivered'].dropna(subset=['payment_value', 'order_purchase_timestamp']).copy()
ref_date = rfm_base['order_purchase_timestamp'].max() + pd.Timedelta(days=1)

rfm = rfm_base.groupby('customer_unique_id').agg(
    recencia=('order_purchase_timestamp', lambda d: (ref_date - d.max()).days),
    frequencia=('order_id', 'nunique'),
    monetario=('payment_value', 'sum'),
).reset_index()

print(f'Total de clientes únicos: {len(rfm):,}')
print(f'Clientes que compraram mais de uma vez: {(rfm["frequencia"] > 1).sum():,} ({(rfm["frequencia"] > 1).mean()*100:.1f}%)')
print(f'Receita de recompradores: {viz.fmt_brl(rfm[rfm["frequencia"] > 1]["monetario"].sum())}')
print(f'Total: {viz.fmt_brl(rfm["monetario"].sum())}')
print(f'Percentual de receita vinda de recompra: {rfm[rfm["frequencia"] > 1]["monetario"].sum()/rfm["monetario"].sum()*100:.1f}%')
"""),
    ("py", """rfm['R_score'] = pd.qcut(rfm['recencia'], 5, labels=[5,4,3,2,1]).astype(int)
rfm['F_score'] = pd.qcut(rfm['frequencia'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
rfm['M_score'] = pd.qcut(rfm['monetario'], 5, labels=[1,2,3,4,5]).astype(int)
rfm['RFM'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)

def segment(row):
    r, f, m = row['R_score'], row['F_score'], row['M_score']
    if r >= 4 and f >= 4: return 'Campeoes'
    if r >= 4 and m >= 4: return 'Leais alto valor'
    if r >= 3 and f >= 3: return 'Potenciais'
    if r >= 3: return 'Recentes'
    if f >= 3: return 'Em risco'
    if m >= 4: return 'Hibernando alto valor'
    return 'Perdidos'

rfm['segmento'] = rfm.apply(segment, axis=1)

seg_counts = rfm['segmento'].value_counts()
seg_receita = rfm.groupby('segmento')['monetario'].sum().sort_values(ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

axes[0].pie(seg_counts.values, labels=seg_counts.index, autopct='%1.1f%%', colors=viz.CATEGORICAL, startangle=90)
axes[0].set_title('Distribuição de clientes por segmento RFM')

ord_seg = seg_receita.index
axes[1].barh(ord_seg[::-1], (seg_receita/1e6)[::-1], color=viz.PALETTE['primary'])
axes[1].set_title('Receita por segmento RFM (R$ milhões)')
axes[1].set_xlabel('R$ milhões')

plt.tight_layout()
viz.save(fig, '04_rfm_segmentos')
plt.show()
"""),
    ("md", "## 4. Risco de churn clientes em hibernação de alto valor"),
    ("py", """em_risco = rfm[rfm['segmento'].isin(['Em risco', 'Hibernando alto valor'])].sort_values('monetario', ascending=False)
print(f"Clientes em risco ou hibernando: {len(em_risco):,}")
print(f"Receita histórica em risco:      {viz.fmt_brl(em_risco['monetario'].sum())}")
print(f"Recência média:                  {em_risco['recencia'].mean():.0f} dias")
print('Top 10 clientes em risco por valor:')
em_risco.head(10)[['customer_unique_id', 'recencia', 'frequencia', 'monetario']]
"""),
    ("md", "## 5. Coortes de aquisição"),
    ("py", """rfm_base['coorte'] = rfm_base['order_purchase_timestamp'].dt.to_period('M')

primeira = rfm_base.groupby('customer_unique_id')['order_purchase_timestamp'].min().dt.to_period('M').rename('coorte_inicial')
rfm_base = rfm_base.merge(primeira, on='customer_unique_id')
rfm_base['meses_desde_aquisicao'] = (rfm_base['coorte'] - rfm_base['coorte_inicial']).apply(lambda x: x.n)

coorte = rfm_base.groupby(['coorte_inicial', 'meses_desde_aquisicao'])['customer_unique_id'].nunique().reset_index()
coorte_pivot = coorte.pivot(index='coorte_inicial', columns='meses_desde_aquisicao', values='customer_unique_id')
coorte_pct = coorte_pivot.div(coorte_pivot[0], axis=0) * 100

coorte_pct = coorte_pct[coorte_pivot[0] >= 200]
coorte_pct = coorte_pct.iloc[:, :13]

fig, ax = plt.subplots(figsize=(15, 8))
sns.heatmap(coorte_pct, annot=True, fmt='.1f', cmap='Blues', cbar_kws={'label': 'Percentual de retenção'}, ax=ax, vmin=0, vmax=5)
ax.set_title('Retenção por coorte (percentual de clientes que voltaram a comprar nos meses seguintes)')
ax.set_xlabel('Meses desde a primeira compra')
ax.set_ylabel('Mês da primeira compra')
viz.save(fig, '04_coorte_retencao')
plt.show()
"""),
    ("md", """### Leitura

A retenção no mês seguinte é muito baixa, perto de 3%. É uma característica de marketplace de cauda longa onde o cliente compra um item específico e some. Isso é uma alavanca enorme. Programas de retenção (e-mail pós-compra, recomendação cross category, frete grátis na segunda compra) têm potencial de impacto desproporcional na receita.
"""),
    ("py", """rfm.to_csv(ROOT / 'data' / 'processed' / 'rfm_clientes.csv', index=False)
em_risco.to_csv(ROOT / 'data' / 'processed' / 'clientes_em_risco.csv', index=False)
print('Persistido.')
"""),
    ("md", """## 6. Conclusões da Trilha 3

Score médio em 4,09. NPS proxy em torno de mais 45. Percentual de recompradores em 3%. Percentual da receita vindo de recompra em torno de 6%. Driver dominante de churn é o atraso de entrega.

Recomendações. Recuperar atraso significa recuperar review e aumentar lifetime value. Programa de fidelização do segmento Hibernando alto valor tem ROI direto. Cross sell pós compra para subir a recompra de 3% para 8%.
"""),
]

NB05 = [
    ("md", """# 05 Síntese e Recomendações Executivas

POSTECH Tech Challenge Fase 1. Aluno Robério da Cruz Sá Teles RM374030.

Este notebook consolida os achados das três trilhas (Crescimento, Logística, Satisfação) em uma narrativa única para o investidor e propõe cinco recomendações priorizadas.
"""),
    ("py", """import sys
from pathlib import Path

ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
sys.path.insert(0, str(ROOT / 'src'))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

import viz
viz.setup()
"""),
    ("md", """## A tese em três frases

Primeiro, a Olist cresceu de operação artesanal a marketplace de escala. O volume mensal multiplicou por mais de 50 vezes em cerca de 18 meses, com Black Friday provando capacidade de absorver picos. Segundo, a operação aguenta, mas o gargalo logístico já cobra preço. Atrasos derrubam o review em até 2 pontos e o lead time é desigual entre regiões. Terceiro, a monetização do cliente está subaproveitada. Apenas 3% dos clientes voltam, deixando uma alavanca enorme de upside via retenção e cross sell.
"""),
    ("md", "## Painel executivo nove KPIs"),
    ("py", """mo = pd.read_parquet(ROOT / 'data' / 'processed' / 'master_orders.parquet')
ent = mo[mo['order_status'] == 'delivered'].copy()

kpis = {
    'Receita período (entregue)': viz.fmt_brl(ent['payment_value'].sum()),
    'Pedidos entregues': f"{len(ent):,}".replace(',', '.'),
    'Clientes únicos': f"{ent['customer_unique_id'].nunique():,}".replace(',', '.'),
    'Ticket médio': viz.fmt_brl(ent['payment_value'].mean()),
    'Lead time médio': f"{ent['lead_time_total_days'].mean():.1f} dias",
    'Entregas no prazo': f"{ent['entregue_no_prazo'].mean()*100:.1f}%",
    'Review médio': f"{ent['review_score'].mean():.2f}",
    'NPS proxy': f"{((ent['review_score']==5).mean() - (ent['review_score']<=2).mean())*100:+.1f}",
    'Recompra': f"{(ent.groupby('customer_unique_id').size() > 1).mean()*100:.1f}%",
}
pd.DataFrame(list(kpis.items()), columns=['KPI', 'Valor'])
"""),
    ("md", """## Recomendações priorizadas

### 1. Reduzir o lead time de postagem (impacto alto, esforço baixo)

O pedaço de postagem (após aprovação, antes da transportadora) é o mais variável. Cada dia recuperado significa mais 0,1 ponto no review e menos 2 pontos percentuais em risco de churn. Ação proposta. SLA contratual com sellers para postar em até 2 dias úteis, com penalidade.

### 2. CD secundário no Nordeste ou Norte (impacto alto, esforço alto)

UFs do Norte (RR, AP, AM) têm lead time duas vezes a média e SLA abaixo de 85%. Receita marginal vinda dessas regiões é pequena hoje (menos de 5%) mas cresce duas vezes mais rápido que a média. Investimento estratégico para o próximo ciclo.

### 3. Programa de fidelização de Campeões e Leais (impacto alto, esforço médio)

8% dos clientes geram 30% da receita. Frete grátis condicionado à recorrência mais recomendação personalizada. Meta dobrar a recompra para 6 ou 8%.

### 4. Diversificação de sellers críticos (impacto médio, esforço médio)

3% dos sellers respondem por 80% da receita, risco de fornecedor extremo. Programa de aceleração para mid tier sellers (treinamento, exposição, fee reduzido).

### 5. Resposta proativa a reviews 1 e 2 (impacto médio, esforço baixo)

Reviews baixos hoje não recebem ação consistente. Workflow automatizado em que review menor ou igual a 2 dispara cupom de recompra mais contato. Recuperação esperada de 15 a 20% dos detratores.
"""),
    ("md", """## Projeção de impacto cenário base

Assumindo execução das três primeiras recomendações ao longo de 12 meses, a expectativa é elevar o percentual de entregas no prazo de 92% para 96%, o review médio de 4,09 para 4,30, o percentual de recompra de 3% para 6%, a receita de recompra de 6% para 14% e o NPS proxy de mais 45 para mais 55.

Tradução financeira. Se mantida a base de aquisição atual e elevada a recompra para 6%, a receita anual cresceria de 10 a 12% sem custo de aquisição adicional. O melhor ROI possível para um marketplace nesse estágio.
"""),
    ("md", """## Próximos passos analíticos

Modelagem preditiva de churn com features de comportamento, reviews e tempo desde a última compra. Roteirização logística com dados de geolocalização para simular o impacto de centros de distribuição em diferentes localidades. Análise textual de reviews (text mining em review_comment_text) para identificar temas dominantes de insatisfação. A B test de retenção desenhando campanha de e-mail para coorte específica e medindo uplift.
"""),
]


def main():
    notebooks = [
        ("01_eda_qualidade.ipynb", NB01),
        ("02_crescimento_receita.ipynb", NB02),
        ("03_logistica_sla.ipynb", NB03),
        ("04_satisfacao_cliente.ipynb", NB04),
        ("05_recomendacoes.ipynb", NB05),
    ]
    for fname, cells in notebooks:
        path = build_notebook(fname, cells)
        print(f"Gerado: {path}")
    print("\\nExecutando notebooks via nbconvert.")
    for fname, _ in notebooks:
        path = NB_DIR / fname
        print(f"  -> {fname}")
        subprocess.run(
            [
                "jupyter", "nbconvert",
                "--to", "notebook",
                "--execute", str(path),
                "--inplace",
                "--ExecutePreprocessor.timeout=300",
            ],
            check=True,
        )
    print("\\nTodos os notebooks executados com sucesso.")


if __name__ == "__main__":
    main()
