import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os
from matplotlib.ticker import MaxNLocator

# ==================================================
# CONFIGURAÇÕES
# ==================================================
INPUT_FILE = "springer\classificacao_artigos_springer.xlsx"
OUTPUT_DIR = "analysis_figures_springer"
LANGUAGE = "english"  # english/portuguese

# Set style for scientific publications
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")
#plt.style.use('default')
#sns.set_style("whitegrid")
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman']
plt.rcParams['font.size'] = 12
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12
plt.rcParams['legend.fontsize'] = 12
plt.rcParams['figure.titlesize'] = 18

# Criar diretório de saída
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Textos em inglês
TEXTS = {
    'relevance_dist': "Distribution of Relevance Scores",
    'relevance_x': "Relevance Score (1-5)",
    'relevance_y': "Number of Articles",
    'category_term_dist': "Average Term Count per Category",
    'term_count': "Average Term Count",
    'category': "Category",
    'top_authors': "Most Prolific Authors",
    'article_count': "Number of Articles",
    'author': "Author",
    'score_dist': "Distribution of Final Scores",
    'score_range': "Score Range",
    'score_freq': "Number of Articles",
    'category_corr': "Correlation Between Research Categories",
    'term_count_heat': "Term Count Distribution by Category and Relevance",
    'relevance_level': "Relevance Level",
    'publication_trend': "Publication Trends by Year",
    'year': "Year",
    'publications': "Number of Publications",
    'avg_relevance': "Average Relevance"
}

# ==================================================
# CARREGAR DADOS
# ==================================================
print(f"Loading data from {INPUT_FILE}...")
df = pd.read_excel(INPUT_FILE)

# Mapear nomes das categorias para inglês
category_map = {
    'Relevância Temática_Contagem': 'Thematic Relevance',
    'Modelo IAM_Contagem': 'IAM Models',
    'Risco Físico_Contagem': 'Physical Risk',
    'Resolução Espacial_Contagem': 'Spatial Resolution',
    'Adaptação_Contagem': 'Adaptation',
    'Custos_Contagem': 'Costs',
    'Justiça Climática_Contagem': 'Climate Justice'
}

# Renomear colunas
for pt, en in category_map.items():
    if pt in df.columns:
        df.rename(columns={pt: en}, inplace=True)

# ==================================================
# FUNÇÕES AUXILIARES
# ==================================================
def save_figure(fig, filename):
    """Salvar figura em alta resolução"""
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=300, bbox_inches='tight')
    print(f"Saved: {path}")

def set_academic_labels(ax, title, xlabel, ylabel):
    """Configurar estilo acadêmico para gráficos"""
    ax.set_title(title, fontsize=16, pad=20)
    ax.set_xlabel(xlabel, fontsize=12, labelpad=10)
    ax.set_ylabel(ylabel, fontsize=12, labelpad=10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#d5d5d5')
    ax.spines['bottom'].set_color('#d5d5d5')
    ax.tick_params(axis='both', which='both', length=0)

# ==================================================
# GRÁFICO 1: DISTRIBUIÇÃO DE RELEVÂNCIA
# ==================================================
print("Creating relevance distribution plot...")
fig, ax = plt.subplots(figsize=(10, 6))
sns.countplot(x='Relevância (1-5)', data=df, palette="Blues_r", ax=ax)

# Adicionar contagens
for p in ax.patches:
    ax.annotate(f'{int(p.get_height())}', 
                (p.get_x() + p.get_width() / 2., p.get_height()),
                ha='center', va='center', fontsize=11, color='black',
                xytext=(0, 5), textcoords='offset points')

set_academic_labels(ax, TEXTS['relevance_dist'], 
                    TEXTS['relevance_x'], TEXTS['relevance_y'])
save_figure(fig, "01_relevance_distribution.png")
plt.close()

# ==================================================
# GRÁFICO 2: DISTRIBUIÇÃO DE TERMOS POR CATEGORIA
# ==================================================
print("Creating term distribution by category plot...")
categories = list(category_map.values())
category_means = df[categories].mean().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(12, 7))
sns.barplot(x=category_means.values, y=category_means.index, 
            palette="viridis", ax=ax)

# Adicionar valores
for i, v in enumerate(category_means.values):
    ax.text(v + 0.05, i, f"{v:.2f}", va='center', fontsize=11)

set_academic_labels(ax, TEXTS['category_term_dist'], 
                    TEXTS['term_count'], TEXTS['category'])
save_figure(fig, "02_category_term_distribution.png")
plt.close()

# ==================================================
# GRÁFICO 3: TOP AUTORES MAIS PROLÍFICOS
# ==================================================
print("Creating top authors plot...")
top_authors = df['Autor Principal'].value_counts().head(10)

fig, ax = plt.subplots(figsize=(12, 7))
sns.barplot(x=top_authors.values, y=top_authors.index, 
            palette="rocket_r", ax=ax)

# Adicionar contagens
for i, v in enumerate(top_authors.values):
    ax.text(v + 0.2, i, str(v), va='center', fontsize=11)

set_academic_labels(ax, TEXTS['top_authors'], 
                    TEXTS['article_count'], TEXTS['author'])
save_figure(fig, "03_top_authors.png")
plt.close()

# ==================================================
# GRÁFICO 4: DISTRIBUIÇÃO DE PONTUAÇÕES FINAIS
# ==================================================
print("Creating score distribution plot...")
fig, ax = plt.subplots(figsize=(10, 6))
sns.histplot(df['Pontuação Final'], bins=20, kde=True, 
             color="#3498db", ax=ax)

set_academic_labels(ax, TEXTS['score_dist'], 
                    TEXTS['score_range'], TEXTS['score_freq'])
save_figure(fig, "04_score_distribution.png")
plt.close()

# ==================================================
# GRÁFICO 5: CORRELAÇÃO ENTRE CATEGORIAS
# ==================================================
print("Creating category correlation heatmap...")
corr_matrix = df[categories].corr()

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm", 
            center=0, linewidths=.5, ax=ax)

set_academic_labels(ax, TEXTS['category_corr'], "", "")
save_figure(fig, "05_category_correlation.png")
plt.close()

# ==================================================
# GRÁFICO 6: DISTRIBUIÇÃO DE TERMOS POR RELEVÂNCIA
# ==================================================
print("Creating term count by relevance plot...")
# Agrupar por relevância e calcular médias
relevance_groups = df.groupby('Relevância (1-5)')[categories].mean().reset_index()

# Transformar para formato longo
melted = relevance_groups.melt(id_vars='Relevância (1-5)', 
                               var_name='Category', 
                               value_name='Mean Count')

fig, ax = plt.subplots(figsize=(12, 8))
sns.barplot(x='Relevância (1-5)', y='Mean Count', hue='Category', 
            data=melted, palette="Set2", ax=ax)

set_academic_labels(ax, TEXTS['term_count_heat'], 
                    TEXTS['relevance_level'], TEXTS['term_count'])
ax.legend(title='Category', bbox_to_anchor=(1.05, 1), loc='upper left')
save_figure(fig, "06_term_count_by_relevance.png")
plt.close()

# ==================================================
# GRÁFICO 7: TOP ARTIGOS POR PONTUAÇÃO
# ==================================================
print("Creating top articles plot...")
top_articles = df.nlargest(10, 'Pontuação Final')[['Autor Principal', 'Pontuação Final']]
top_articles['Label'] = top_articles['Autor Principal'] + ' (' + top_articles['Pontuação Final'].astype(str) + ')'

fig, ax = plt.subplots(figsize=(12, 8))
sns.barplot(x='Pontuação Final', y='Autor Principal', 
            data=top_articles, palette="mako", ax=ax)

# Adicionar pontuações
for i, v in enumerate(top_articles['Pontuação Final']):
    ax.text(v + 0.5, i, f"{v:.1f}", va='center', fontsize=11)

set_academic_labels(ax, "Top Articles by Final Score", 
                    "Final Score", "Author")
save_figure(fig, "07_top_articles.png")
plt.close()

# ==================================================
# GRÁFICO 8: RELAÇÃO ENTRE RELEVÂNCIA E PONTUAÇÃO
# ==================================================
print("Creating relevance vs score plot...")
fig, ax = plt.subplots(figsize=(10, 7))
sns.boxplot(x='Relevância (1-5)', y='Pontuação Final', 
            data=df, palette="Set3", ax=ax)

set_academic_labels(ax, "Final Score Distribution by Relevance Level", 
                    "Relevance Level", "Final Score")
save_figure(fig, "08_relevance_vs_score.png")
plt.close()

print("\nAnalysis complete! All figures saved to:", OUTPUT_DIR)