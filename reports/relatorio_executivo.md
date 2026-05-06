---
title: Relatório Executivo Olist E-commerce
subtitle: Análise para investidores e acionistas
author: Robério da Cruz Sá Teles RM374030
date: POSTECH Tech Challenge Fase 1
---

# Sumário Executivo

**Repositório do projeto:** <https://github.com/satelesroberio/fiap-tech-challenge>

**Apresentação executiva:** [docs/apresentacao_executiva.pptx](https://github.com/satelesroberio/fiap-tech-challenge/blob/main/docs/apresentacao_executiva.pptx)

A Olist é um marketplace brasileiro que conecta sellers de pequeno e médio porte
a múltiplas frentes de venda online. Este relatório analisa cerca de 100 mil pedidos
realizados entre setembro de 2016 e outubro de 2018, com o objetivo de oferecer a
investidores e acionistas uma leitura objetiva sobre tração de receita, eficiência
logística, satisfação do cliente e alavancas de crescimento.

A tese que emerge dos dados é direta. A Olist demonstrou capacidade comprovada de
escalar volume e absorver picos sazonais, mas opera com dois pontos de atenção
crônicos: dependência alta de poucos sellers e baixa recompra. Ambos são endereçáveis
no curto prazo com investimento moderado, e juntos representam a diferença entre
um marketplace transacional e uma plataforma de relacionamento.

# 1. Contexto e Metodologia

## Sobre o dataset

O Brazilian E-Commerce Public Dataset by Olist reúne nove tabelas relacionais com
dados anonimizados de 99.441 pedidos. Inclui informações de clientes, vendedores,
itens, produtos, pagamentos, avaliações e geolocalização por CEP. Os dados foram
disponibilizados pela própria Olist via Kaggle e refletem operações reais.

## Abordagem analítica

Adotamos três trilhas analíticas complementares.

A primeira, **Crescimento e Receita**, examina a evolução mensal de pedidos, receita
e ticket médio, identificando concentração por categoria, região e seller.

A segunda, **Logística e SLA**, decompõe o lead time entre compra, aprovação,
postagem e entrega, mensura a aderência ao prazo prometido e correlaciona atraso
com satisfação.

A terceira, **Satisfação do Cliente**, caracteriza o NPS proxy, identifica drivers
de baixa satisfação via regressão logística e segmenta a base por RFM (Recência,
Frequência, Valor) para mapear risco de churn e oportunidades de retenção.

Todos os notebooks são reproduzíveis a partir do repositório GitHub do projeto.

# 2. Painel Executivo (KPIs principais)

| Indicador                        | Valor                |
|----------------------------------|----------------------|
| Pedidos totais no período        | 99.441               |
| Pedidos efetivamente entregues   | 96.478 (97,0%)       |
| Receita acumulada (entregues)    | R$ 15.422.461,77     |
| Clientes únicos                  | 93.358               |
| Ticket médio                     | R$ 159,86            |
| Lead time médio (compra a casa)  | 12,5 dias            |
| Entregas no prazo                | 91,9%                |
| Review score médio               | 4,16 de 5            |
| NPS proxy                        | +46,4                |
| Percentual de recompra           | 3,0%                 |
| Sellers ativos                   | 2.987                |

# 3. Trilha 1 Crescimento e Receita

## Tração comprovada

A operação cresceu de poucos pedidos por mês no início de 2017 para mais de 7 mil
pedidos mensais em meados de 2018. O crescimento anualizado, calculado entre o
primeiro e último mês completo da janela, foi expressivo tanto em volume quanto em
receita, com pico absoluto em **novembro de 2017 (R$ 1.167.255,00)**, evidência
clara de capacidade de absorver Black Friday sem comprometer a operação.

O ticket médio permaneceu estável em torno de R$ 159, sinalizando que o crescimento
vem de aquisição de novos clientes e não de inflação de cesta. Isso é característico
de um marketplace saudável em fase de escala.

![Evolução mensal](figures/02_evolucao_mensal.png)

## Mix de categorias

As três categorias líderes (health_beauty, watches_gifts e bed_bath_table) respondem
por 26,3% da receita, e o top 10 concentra a maior parte do faturamento. A
categoria líder isolada, **health_beauty, representa 9,5% da receita**.

![Top 10 categorias](figures/02_top_categorias.png)

## Concentração geográfica

A receita é fortemente concentrada no eixo Sudeste. **São Paulo sozinho responde
por 37,3% da receita** e SP somado a RJ e MG totalizam 62,5%. Existe espaço
relevante para expansão na Região Sul, Centro-Oeste e Nordeste, principalmente
porque o ticket médio nessas regiões já é compatível com SP.

![Receita por UF](figures/02_receita_uf.png)

## Concentração de sellers (risco)

Apenas **533 sellers em uma base de 2.987 (17,8%) respondem por 80% da receita**.
A curva de Pareto é acentuada e expõe risco de fornecedor. A perda concentrada
desses sellers de elite teria impacto desproporcional no resultado, mas a mesma
concentração também é uma alavanca de gestão. Um programa de fidelização desse
grupo tem ROI alto.

![Pareto de sellers](figures/02_pareto_sellers.png)

# 4. Trilha 2 Logística e SLA

## Distribuição do lead time

O lead time médio total da operação é de **12,5 dias**, com mediana próxima e
percentil 95 em 29,2 dias, indicando uma cauda longa de pedidos com transporte
significativamente acima da média. A aprovação de pagamento é rápida, em poucas
horas, e o transporte (do CD até o cliente) é o pedaço mais longo, mas a etapa
**postagem** (entre aprovação e coleta pela transportadora) é a de maior
variabilidade e a mais controlável internamente.

![Lead time](figures/03_lead_time_distribuicao.png)

## Aderência ao prazo

A Olist entrega no prazo estimado em **91,9% dos pedidos**. Esse número está
consistentemente abaixo da meta de 95% típica de operações de e-commerce maduras.
A série mensal mostra deterioração nos meses de pico, sugerindo que o crescimento
de volume cobra preço operacional.

![SLA mensal](figures/03_sla_mensal.png)

## O custo de um atraso

A correlação entre atraso (em dias) e review_score é negativa e estatisticamente
significativa, em **menos 0,274**. Mais relevante que o coeficiente é a diferença
prática. Pedidos entregues no prazo recebem **review médio de 4,29**, enquanto os
atrasados caem para **2,56**, uma queda de quase 1,7 pontos. Atrasos acima de 10
dias derrubam o score para abaixo de 2,5, território de churn imediato.

![Atraso versus review](figures/03_atraso_vs_review.png)

## Mapa regional

O Norte e Nordeste apresentam lead times bem acima da média. As três UFs com
maior gargalo logístico são **AL, PA e MA**, com lead time da ordem de 18 a 21 dias
e SLA de entrega abaixo de 90%. São rotas onde frete e tempo de transporte criam
uma penalidade de satisfação que limita o crescimento orgânico nessas regiões.

![Desempenho por UF](figures/03_desempenho_uf.png)

# 5. Trilha 3 Satisfação do Cliente

## Distribuição de reviews

O score médio é **4,16 de 5**. Os promotores (review 5) somam **59,2%** e os
detratores (1 ou 2) somam **12,8%**, gerando um NPS proxy de **+46,4**. Esse é um
patamar saudável para um marketplace nesse estágio, ainda que existam 12,8% de
clientes ativamente insatisfeitos cujo gatilho dominante é o atraso.

![Distribuição de reviews](figures/04_distribuicao_reviews.png)

## Drivers de baixa satisfação

A regressão logística aponta a variável **atraso_dias** como o maior preditor
isolado de review baixo. O frete absoluto e o ticket também pesam, mas com efeito
menor que o gargalo operacional. Variáveis comerciais (parcelas, número de itens)
têm efeito marginal. A leitura clara é que **operação logística manda na satisfação**.

![Drivers de satisfação](figures/04_drivers_satisfacao.png)

## RFM e recompra

Apenas **3,0% dos clientes voltam a comprar**. Para um marketplace, é um número
baixo e revela uma alavanca enorme de upside. A maior parte da receita vem de
clientes de uma única compra, o que torna o custo de aquisição diluído em apenas
uma transação.

A segmentação RFM identifica três grupos críticos. **Campeões e Leais alto valor**,
que devem ser fidelizados via programas de recompensa. **Hibernando alto valor**,
clientes com ticket histórico relevante mas sem compras recentes, alvo prioritário
de campanhas de reativação. E **Em risco**, com sinais claros de afastamento.

![Segmentos RFM](figures/04_rfm_segmentos.png)

## Coortes de retenção

A análise de coortes mostra que a retenção no mês seguinte à primeira compra é da
ordem de poucos pontos percentuais. Esse perfil é típico de marketplace de cauda
longa, mas a ausência de qualquer programa estruturado de retenção transforma essa
métrica em oportunidade.

![Coortes de retenção](figures/04_coorte_retencao.png)

# 6. Recomendações Priorizadas

## R1 Reduzir o lead time de postagem (impacto alto, esforço baixo)

A etapa de postagem (entre aprovação e coleta) é a de maior variabilidade e a mais
controlável internamente. Cada dia recuperado se traduz em melhora direta no
review e em redução do risco de churn. Ação. SLA contratual com sellers para
postagem em até dois dias úteis, com penalidade para descumprimento.

## R2 Centro de distribuição secundário no Nordeste ou Norte (impacto alto, esforço alto)

UFs como AL, PA e MA penalizam o lead time e o frete. Ainda que essas regiões
representem fração pequena da receita atual, o crescimento orgânico está bloqueado
pela percepção de prazo. Investimento estratégico para o próximo ciclo.

## R3 Programa de fidelização de Campeões e Leais (impacto alto, esforço médio)

Os sellers de elite (533 de 2.987) e os clientes de maior valor estão concentrados
em segmentos identificáveis. Frete grátis condicionado a recorrência, recomendações
personalizadas e benefícios exclusivos podem dobrar a recompra de 3,0% para 6 a 8%.

## R4 Diversificação de sellers críticos (impacto médio, esforço médio)

Reduzir a dependência dos top sellers exige um programa de aceleração para sellers
de cauda média. Treinamento, exposição preferencial em categorias subatendidas e
fee reduzido por período. Objetivo, dobrar o número de sellers que respondem por
80% da receita.

## R5 Resposta automatizada a reviews 1 e 2 (impacto médio, esforço baixo)

Hoje os 12,8% de detratores não recebem ação consistente. Implementar workflow em
que review menor ou igual a 2 dispara, em até 24 horas, contato proativo, cupom de
recompra e investigação de causa-raiz. Recuperação esperada de 15 a 20% dos
detratores.

# 7. Projeção de Impacto (cenário base, 12 meses)

| Métrica                  | Atual | Meta 12 meses | Δ        |
|--------------------------|-------|---------------|----------|
| Entregas no prazo        | 91,9% | 96,0%         | +4,1 pp  |
| Review médio             | 4,16  | 4,35          | +0,19    |
| Recompra                 | 3,0%  | 6,0%          | +3,0 pp  |
| NPS proxy                | +46,4 | +56           | +9,6     |

A tradução financeira é direta. Mantida a base de aquisição atual e elevada a
recompra para 6%, a receita anual cresceria em torno de **10 a 12% sem custo de
aquisição adicional**. É o melhor retorno possível para um marketplace nesse
estágio, e a maior parte do investimento é em processo, não em capital.

# 8. Próximos Passos Analíticos

Quatro frentes de aprofundamento ficam recomendadas para a próxima fase.

A primeira é **modelagem preditiva de churn**, combinando comportamento, reviews
e tempo desde a última compra para gerar um score acionável.

A segunda é **roteirização logística**, usando dados de geolocalização para
simular o impacto de centros de distribuição em diferentes localidades.

A terceira é **análise textual de reviews**, aplicando text mining em
review_comment_text para identificar temas dominantes de insatisfação além do
prazo.

A quarta é desenhar e operar **A/B tests de retenção** em coortes específicas
para medir o uplift real dos programas propostos.

# 9. Conclusão

A Olist apresenta um perfil financeiro e operacional típico de marketplace em
fase de tração, com tração comprovada de volume, ticket estável, NPS positivo e
operação que sustenta picos sazonais. O upside de valor está concentrado em
duas alavancas claras e endereçáveis no curto prazo: profissionalizar o SLA
logístico e converter compradores únicos em clientes recorrentes. As cinco
recomendações deste relatório são acionáveis dentro de 12 meses e geram
expansão de receita acima de dois dígitos sem custo proporcional de aquisição.

# Apêndice Metodológico

Os notebooks reproduzem todos os números deste relatório a partir dos CSVs
originais do Kaggle. As tabelas mestras (master_orders e master_items) são
geradas pelo módulo src/data_loader.py com regras explícitas de tratamento de
nulos. As métricas de SLA usam exclusivamente pedidos com status "delivered" e
janela de lead time entre 0 e 120 dias. O NPS proxy adota a convenção de
review 5 como promotor e review menor ou igual a 2 como detrator. A coorte de
retenção considera apenas coortes mensais com base mínima de 200 clientes para
evitar ruído estatístico.
