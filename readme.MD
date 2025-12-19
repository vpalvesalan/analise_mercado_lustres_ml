# 🛒 Análise de Oportunidades de Mercado: E-commerce (Mercado Livre)

> **Status:** Concluído ✅  
> **Domínio:** E-commerce / Estratégia de Pricing  
> **Tech Stack:** Python, Pandas, Scikit-learn, Seaborn

## 📋 Sobre o Projeto

Este projeto visa resolver um problema comum para novos vendedores em marketplaces competitivos como o Mercado Livre: **Como encontrar produtos rentáveis sem entrar em guerras de preços com grandes players?**

O objetivo foi identificar "Gaps de Mercado" no nicho de iluminação (foco na marca Sindora). Buscamos produtos que possuem demanda validada, mas que atualmente são vendidos por concorrentes "fracos" (logística ineficiente, reputação baixa ou anúncios mal otimizados).

### 🎯 O Problema de Negócio
Entrar em um mercado saturado competindo com "Titãs" (vendedores Platinum com logística Full) é financeiramente inviável para novos entrantes com pouco capital. A estratégia foi encontrar o **"Sweet Spot"**:
1.  Ticket Médio atrativo (R$ 450 - R$ 1.500).
2.  Concorrência vulnerável (Sem logística Full, Score de vendedor baixo).
3.  Demanda existente (Volume de vendas comprovado).

---

## 🛠️ Tecnologias e Ferramentas

* **Linguagem:** Python 3.12
* **Manipulação de Dados:** Pandas, Numpy
* **Machine Learning:** Scikit-learn (K-Means Clustering)
* **Visualização:** Matplotlib, Seaborn
* **Ambiente:** Jupyter Notebook

---

## 📊 Metodologia

A análise seguiu um pipeline estruturado de Data Science:

1.  **Raspagem ML**: raspagem de dados de vendas com termos específicos como: `Lustres`,  `Candelabro`, `Pendentes` e outros. [Repositório disponível aqui.](https://github.com/vpalvesalan/ML_Scraper)
2.  **Pré-processamento de Dados:** Limpeza de outliers e tratamentos de tipos de dados.
3.  **Análise Exploratória (EDA):**
    * Visualização da dispersão *Preço x Vendas* (Escala Logarítmica).
    * Identificação de correlações entre logística (Full) e volume de conversão.
4.  **Clusterização (Segmentação de Mercado):**
    * Utilização do algoritmo **K-Means** para agrupar produtos baseados em similaridade de performance.
    * Comparação entre abordagens de 3 vs 4 clusters para refinar a segmentação.
5.  **Refinamento Estatístico:**
    * Uso da técnica de interseção de modelos para isolar oportunidades reais e eliminar ruídos estatísticos (outliers de preço).

---

## 💡 Principais Insights e Resultados

A aplicação do K-Means revelou quatro perfis distintos de produtos no mercado, permitindo descartar segmentos não lucrativos e focar na oportunidade real.

### 1. A Descoberta do "Cluster Alvo"
Identificamos um grupo específico de produtos com as seguintes características (Oportunidade):
* **Ticket Médio:** ~R$ 450,00.
* **Vendas:** Volume consistente (~55 vendas/mês), provando demanda.
* **Fragilidade:** A maioria dos vendedores deste grupo **não utiliza o Full** e possui **Score de Reputação baixo (< 3)**.
* **Conclusão Tática:** Um novo entrante com logística ágil e construindo boa reputação pode capturar market share deste grupo rapidamente.

### 2. A Ilusão do Ticket Alto
A análise inicial sugeria um grupo de produtos com ticket médio de R$ 1.000+. No entanto, uma investigação mais a fundo (Média vs Mediana) revelou que este grupo estava inflado por outliers. O ticket real competitivo é, na verdade, próximo de R$ 500,00, ajustando a expectativa de investimento de estoque.

### 3. Visualização dos Dados
O uso de escalas logarítmicas foi essencial para visualizar a cauda longa de vendas, permitindo enxergar oportunidades que estavam "escondidas" visualmente pela dominância dos grandes *best-sellers*.

---

## 📈 Próximos Passos

* **Análise de Sentimento:** Implementar NLP nos comentários dos produtos do "Cluster Alvo" para identificar reclamações recorrentes e melhorar o produto.
* **Monitoramento:** Criar um script para monitorar diariamente o preço desses produtos-alvo.


---

## 👤 Autor

Desenvolvido por **[Alan Alves]** *Cientista de Dados em formação.*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Profile-blue)](https://www.linkedin.com/in/alan-vp-alves/)