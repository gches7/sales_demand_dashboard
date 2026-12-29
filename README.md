# Dashboard de Vendas e Planejamento de Demanda

> Análise de 18 meses e 85 mil pedidos de uma operação de vendas com três canais (App, Site e Marketplace) e presença nas cinco regiões do Brasil. O projeto mostra quando, onde e por qual canal a demanda acontece e projeta os dois meses seguintes, para apoiar decisões de estoque, frota de prestadores e orçamento operacional.

[![Dashboard](https://img.shields.io/badge/Dashboard-abrir-FF4B4B?logo=streamlit&logoColor=white)](https://dash-vendas-n8nsuahpvbzecdfdhgjndr.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)
![LaTeX](https://img.shields.io/badge/LaTeX-008080?logo=latex&logoColor=white)

**[Dashboard interativo](https://dash-vendas-n8nsuahpvbzecdfdhgjndr.streamlit.app/)** · **[One-pager executivo (PDF)](onepager_vendas.pdf)** · **[Notebook da análise](analise_exploratoria_vendas.ipynb)**

> **Sobre os dados:** projeto desenvolvido a partir de um case técnico. Os dados são **fictícios**, fornecidos para o exercício, e não representam nenhuma empresa real. Os resultados demonstram o método, não fatos de mercado.

---

## O problema

A alta liderança de uma operação de vendas precisa planejar os próximos meses, mas só dispõe do registro bruto dos pedidos: data, região, categoria, canal, quantidade e valor. Três decisões dependem dessa leitura:

- **Estoque:** quando reforçar ou reduzir a reposição, e em quais categorias?
- **Frota de prestadores:** como distribuir a capacidade entre regiões e dias da semana?
- **Orçamento operacional:** que volume de pedidos e faturamento esperar nos próximos 2 meses?

Para respondê-las, o projeto investiga a **sazonalidade** dos pedidos, o **volume por região** e o **desempenho dos canais de venda**. O resultado precisa servir a dois públicos: quem decide, que recebe um dashboard e uma síntese de uma página, e quem audita a análise, que encontra o código e a validação da projeção.

O trabalho foi dividido em quatro entregas:

| Entrega | O que foi feito | Onde está |
|---|---|---|
| Tratamento de dados | Validação de tipos, nulos, duplicatas e granularidade, com relatório de qualidade | `dash.py`, `analise_exploratoria_vendas.ipynb` |
| Dashboard executivo | Aplicação em Streamlit com 4 abas e filtros globais | `dash.py` |
| Projeção de demanda | Estimativa de 2 meses, com backtest de origem móvel | `dash.py` |
| Síntese executiva | One-pager com insights, automações e recomendações | `onepager_vendas.pdf` |

## Principais resultados

| Faturamento | Pedidos | Ticket médio | Itens vendidos |
|:---:|:---:|:---:|:---:|
| R$ 14,0 mi | 85.075 | R$ 165,11 | 340.463 |

*Período: janeiro de 2025 a junho de 2026.*

### O domingo fatura 42% menos que a quarta-feira

![Faturamento médio por dia da semana](onepager/fig_dia_semana.png)

São R$ 17,3 mil contra R$ 29,9 mil por dia, em média. A diferença vem do **número de pedidos** (105 contra 179 por dia), não do ticket médio, e aparece em todas as regiões, categorias e canais. Para a operação, é um sinal útil para dimensionar a frota ao longo da semana.

### O ano tem vale em fevereiro e pico em novembro e dezembro

![Evolução mensal do faturamento](onepager/fig_evolucao_mensal.png)

O faturamento vai de R$ 0,54 mi em fevereiro de 2025 a R$ 1,04 mi em novembro. O primeiro semestre de 2026 ficou **22,6% acima** do mesmo período de 2025.

### A receita é concentrada

- **Canal:** o App responde por 55,1% do faturamento, o Site por 29,9% e o Marketplace por 15,0%.
- **Categoria:** Eletrônicos geram 60,5% do faturamento com 13,9% dos pedidos, por causa do ticket médio de R$ 717.
- **Região:** o Sudeste concentra 41,7% das vendas, seguido por Nordeste (20,4%) e Sul (19,5%).

## O dashboard

| Aba | Conteúdo |
|---|---|
| **Visão Geral** | Indicadores, evolução diária, semanal ou mensal e destaques do período |
| **Distribuição Geográfica** | Mapa por macrorregião, ranking, pedidos por região × dia da semana e evolução regional |
| **Categorias e Canais** | Participação, cruzamento categoria × canal e ticket médio |
| **Sazonalidade e Planejamento** | Padrões semanais e mensais, indicadores de demanda, projeção e backtest |

Os filtros de período, região, categoria e canal valem para todas as abas. A projeção é a exceção: ela ignora o filtro de período e usa todo o histórico até o último mês completo. Também é possível enviar outro CSV com as mesmas colunas.

## Projeção de demanda

**Método:** média móvel ponderada dos 3 últimos meses completos, com pesos de 20%, 30% e 50%, do mais antigo ao mais recente. O segundo mês usa o primeiro mês projetado.

| Mês | Faturamento | Pedidos | Itens |
|---|---:|---:|---:|
| Jul/2026 | R$ 877 mil | 5.256 | 21.003 |
| Ago/2026 | R$ 880 mil | 5.273 | 21.046 |

**Validação:** cada previsão do backtest usa apenas os dados disponíveis até a sua origem. O erro abaixo é o MAPE do faturamento.

| Horizonte | Janelas | Média ponderada | Média histórica |
|---|---:|---:|---:|
| 1 mês | 15 | **11,9%** | 14,2% |
| 2 meses | 14 | 15,9% | **15,8%** |

A média ponderada ajuda no horizonte de 1 mês, mas não supera a média histórica no de 2 meses. Um teste adicional, fora do dashboard, mostrou que repetir o último mês erra 9,5% a 1 mês. Por isso, a projeção deve ser lida como referência de planejamento, e a troca do método é o próximo passo natural.

## Como executar

```bash
pip install -r requirements.txt
streamlit run dash.py
```

Para o notebook e as figuras do one-pager:

```bash
pip install jupyter matplotlib scipy geopandas
jupyter notebook analise_exploratoria_vendas.ipynb
python onepager/gerar_figuras.py
```

O PDF é gerado a partir de `onepager/onepager.tex`, em qualquer distribuição LaTeX ou no Overleaf.

## Estrutura

```
├── dash.py                  # Dashboard: limpeza, métricas, projeção, gráficos e interface
├── analise_exploratoria_vendas.ipynb   # Análise exploratória e tendência linear
├── onepager_vendas.pdf      # Síntese executiva
├── dados_pedidos_fake - dados_pedidos_fake.csv   # Cópia da base lida pelo notebook
├── data/
│   ├── dados_pedidos_fake - dados_pedidos_fake.csv
│   └── regioes_brasil.geojson
├── onepager/
│   ├── onepager.tex
│   ├── gerar_figuras.py
│   └── fig_*.png
└── requirements.txt
```

### Dicionário de dados

| Coluna | Descrição |
|---|---|
| `order_id` | Identificador único do pedido |
| `data_pedido` | Data do pedido |
| `regiao` | Macrorregião do Brasil |
| `categoria` | Categoria do produto |
| `canal_venda` | App, Site ou Marketplace |
| `quantidade` | Itens no pedido |
| `valor_total` | Valor total do pedido (R$) |

## Limitações

- **Dados fictícios e já limpos:** não havia nulos nem duplicatas, então as regras de tratamento funcionam como validação.
- **Histórico curto:** 18 meses não bastam para estimar a sazonalidade anual com segurança.
- **Sem dados de estoque, custo, conversão ou frota:** as recomendações do one-pager são hipóteses a validar.

## Próximos passos

- Comparar a projeção com métodos sazonais e com a repetição do último mês.
- Reescrever o tratamento e as métricas em SQL.
- Ajustar a projeção pelo número de dias e pelo dia da semana.

## Autor

**Gabriel Ché** · [Portfólio](https://gches7.github.io) · [GitHub](https://github.com/gches7) · [LinkedIn](https://www.linkedin.com/in/gabriel-che)
