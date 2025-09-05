import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

# Configurações
INPUT_FILE = "swot_scoring_results.xlsx"
OUTPUT_DIR = "figures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Paleta de cores profissional
PALETTE = sns.color_palette("viridis")
sns.set_style("whitegrid")
plt.rcParams.update({
    'font.size': 10,
    'font.family': 'sans-serif',
    'axes.titlesize': 12,
    'axes.labelsize': 10
})

# Ler os dados e converter colunas numéricas
def load_and_convert_data(file_path):
    df = pd.read_excel(file_path)
    
    # Lista de colunas numéricas que podem ter vírgula como separador decimal
    numeric_cols = ['S_mean_raw', 'W_mean_raw', 'O_mean_raw', 'T_mean_raw',
                    'S_norm', 'W_norm', 'O_norm', 'T_norm', 'RP', 'PO']
    
    # Adicionar colunas SPS_alpha
    sps_cols = [col for col in df.columns if col.startswith('SPS_alpha')]
    numeric_cols.extend(sps_cols)
    
    # Converter colunas numéricas
    for col in numeric_cols:
        if col in df.columns:
            # Converter para string, substituir vírgula por ponto e converter para float
            df[col] = df[col].astype(str).str.replace(',', '.').astype(float)
    
    return df

# Carregar dados
df = load_and_convert_data(INPUT_FILE)

# Definir itens de SWOT com os novos nomes
S_ITEMS = [
    'S1: IAM or Energy Focus',
    'S2: Sectoral Feedbacks',
    'S3: Methodological Transparency'
]
W_ITEMS = [
    'W1: Physical Risk Analysis',
    'W2: Spatial Resolution',
    'W3: Adaptation Cost Accounting'
]
O_ITEMS = [
    'O1: Adaptation Costs Integration',
    'O2: Climate Data',
    'O3: Stakeholder Equity Design'
]
T_ITEMS = [
    'T1: Climate Justice',
    'T2: Model Assumption Bias',
    'T3: Policy Misalignment'
]
ALL_ITEMS = S_ITEMS + W_ITEMS + O_ITEMS + T_ITEMS

# Função para encurtar nomes para exibição
def shorten_name(name):
    # Remove o prefixo (ex: "S1: ")
    if ": " in name:
        return name.split(": ")[1]
    return name

# 1. Gráfico de desempenho médio por dimensão SWOT
def plot_quadrant_performance(df):
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Calcular médias
    s_mean = df['S_norm'].mean()
    w_mean = df['W_norm'].mean()
    o_mean = df['O_norm'].mean()
    t_mean = df['T_norm'].mean()
    
    # Dados para o gráfico
    quadrants = ['Strengths', 'Weaknesses', 'Opportunities', 'Threats']
    values = [s_mean, w_mean, o_mean, t_mean]
    colors = [PALETTE[2], PALETTE[3], PALETTE[4], PALETTE[1]]
    
    # Criar gráfico de barras
    bars = ax.bar(quadrants, values, color=colors)
    
    # Adicionar valores nas barras
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height:.2f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom')
    
    # Configurações do gráfico
    ax.set_ylim(0, 1)
    ax.set_ylabel('Normalized Score (0-1)')
    ax.set_title('Average SWOT Quadrant Performance Across Studies')
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/quadrant_performance.png", dpi=300)
    plt.close()

# 2. Mapa de calor de itens SWOT - COM AJUSTES
def plot_swot_heatmap(df):
    # Calcular médias para cada item
    item_means = df[ALL_ITEMS].mean().reset_index()
    item_means.columns = ['Item', 'Mean_Score']
    
    # Adicionar categorias
    item_means['Category'] = ['Strength']*3 + ['Weakness']*3 + ['Opportunity']*3 + ['Threat']*3
    
    # Encurtar nomes para exibição
    item_means['Short_Name'] = item_means['Item'].apply(shorten_name)
    
    # Criar figura
    plt.figure(figsize=(12, 8))  # Tamanho aumentado
    cmap = LinearSegmentedColormap.from_list('swot', ['#e74c3c', '#f39c12', '#2ecc71', '#3498db'])
    
    # Plotar mapa de calor com anotações menores
    pivot_table = item_means.pivot_table(index='Category', columns='Short_Name', values='Mean_Score')
    sns.heatmap(pivot_table, annot=True, fmt=".2f", cmap=cmap, 
                cbar_kws={'label': 'Average Score (1-5)'},
                annot_kws={"size": 9})  # Tamanho da fonte reduzido
    
    plt.title('SWOT Element Analysis Across Studies', fontsize=12)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/swot_heatmap.png", dpi=300)
    plt.close()

# 3. Matriz SWOT visual - COM NOVO LAYOUT E CORES
def create_swot_matrix(df):
    # Calcular médias para cada item
    s_means = df[S_ITEMS].mean()
    w_means = df[W_ITEMS].mean()
    o_means = df[O_ITEMS].mean()
    t_means = df[T_ITEMS].mean()
    
    # Criar figura
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.axis('off')
    
    # Configurações de texto
    title_font = {'fontsize': 16, 'fontweight': 'bold', 'ha': 'center'}
    cat_font = {'fontsize': 14, 'fontweight': 'bold', 'ha': 'center', 'color': '#333333'}
    item_font = {'fontsize': 10, 'ha': 'left', 'va': 'top'}
    
    # Cores de fundo para cada quadrante
    quadrant_colors = {
        'Weaknesses': '#FFCCCC',    # Vermelho claro
        'Threats': '#FFE5CC',       # Laranja claro
        'Strengths': '#CCFFCC',     # Verde claro
        'Opportunities': '#CCE5CC'  # Verde mais intenso
    }
    
    # Desenhar retângulos de fundo para cada quadrante (usando coordenadas de figura)
    ax.add_patch(Rectangle((0.00, 0.50), 0.50, 0.50, color=quadrant_colors['Weaknesses'], alpha=0.7, transform=ax.transAxes))
    ax.add_patch(Rectangle((0.50, 0.50), 0.50, 0.50, color=quadrant_colors['Strengths'], alpha=0.7, transform=ax.transAxes))
    ax.add_patch(Rectangle((0.00, 0.00), 0.50, 0.50, color=quadrant_colors['Threats'], alpha=0.7, transform=ax.transAxes))
    ax.add_patch(Rectangle((0.50, 0.00), 0.50, 0.50, color=quadrant_colors['Opportunities'], alpha=0.7, transform=ax.transAxes))
    
    # Função para formatar texto dos itens
    def format_items(means, x, y, max_width=0.4):
        text = ""
        for item, mean_val in means.items():
            short = shorten_name(item)
            text += f"• {short}: {mean_val:.2f}\n"
        ax.text(x, y, text.strip(), **item_font, 
                bbox=dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.8),
                transform=ax.transAxes)
    
    # Quadrantes SUPERIORES (Weaknesses e Strengths)
    ax.text(0.25, 0.85, "WEAKNESSES", **cat_font)
    format_items(w_means, 0.05, 0.65)
    
    ax.text(0.75, 0.85, "STRENGTHS", **cat_font)
    format_items(s_means, 0.55, 0.65)
    
    # Quadrantes INFERIORES (Threats e Opportunities)
    ax.text(0.25, 0.35, "THREATS", **cat_font)
    format_items(t_means, 0.05, 0.15)
    
    ax.text(0.75, 0.35, "OPPORTUNITIES", **cat_font)
    format_items(o_means, 0.55, 0.15)
    
    # Desenhar linhas divisórias
    ax.axvline(x=0.5, ymin=0, ymax=1, color='k', linewidth=2)
    ax.axhline(y=0.5, xmin=0, xmax=1, color='k', linewidth=2)
    
    # Adicionar título
    plt.title('Aggregated SWOT Analysis of Climate-Economy Models', **title_font, pad=20)
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/swot_matrix.png", dpi=300, bbox_inches='tight')
    plt.close()

# 4. Gráfico de desempenho estratégico (RP vs PO)
def plot_strategic_position(df):
    plt.figure(figsize=(8, 8))
    
    # Verificar se existe coluna de identificação
    identifier = 'Paper_id' if 'Paper_id' in df.columns else None
    if identifier is None:
        identifier = 'paper_id' if 'paper_id' in df.columns else None
    if identifier is None:
        # Criar identificadores numéricos se não houver coluna de ID
        df['study_id'] = [f'Study {i+1}' for i in range(len(df))]
        identifier = 'study_id'
    
    # Plotar quadrantes
    plt.fill_between([0, 1], [0, 0], [1, 1], color='#2ecc70', alpha=0.1, label='Advantage Zone')
    plt.fill_between([-1, 0], [0, 0], [1, 1], color='#3498db', alpha=0.1, label='Opportunity Zone')
    plt.fill_between([-1, 0], [-1, -1], [0, 0], color='#e74c3c', alpha=0.1, label='Vulnerability Zone')
    plt.fill_between([0, 1], [-1, -1], [0, 0], color='#f39c12', alpha=0.1, label='Stability Zone')
    
    # Plotar estudos
    for i, row in df.iterrows():
        plt.scatter(row['RP'], row['PO'], s=150, edgecolor='k', label=row[identifier])
    
    # Linhas de referência
    plt.axvline(0, color='k', linestyle='--', alpha=0.5)
    plt.axhline(0, color='k', linestyle='--', alpha=0.5)
    
    # Configurações
    plt.xlabel('Resilience Potential (RP = S - W)')
    plt.ylabel('Policy Opportunity (PO = O - T)')
    plt.title('Strategic Position of Climate-Economy Models')
    plt.xlim(-1, 1)
    plt.ylim(-1, 1)
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.legend(title='Study ID', bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/strategic_position.png", dpi=300)
    plt.close()

# 5. Radar plot para estudos selecionados
def plot_radar_chart(df, paper_ids):
    # Configurar ângulos
    categories = ALL_ITEMS
    N = len(categories)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]  # Fechar o círculo
    
    # Criar figura
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    
    # Plotar cada estudo
    for pid in paper_ids:
        # Encontrar o estudo pelo ID
        if 'Paper_id' in df.columns:
            row = df[df['Paper_id'] == pid].iloc[0]
        elif 'paper_id' in df.columns:
            row = df[df['paper_id'] == pid].iloc[0]
        else:
            # Usar índice se não houver coluna de ID
            row = df.iloc[pid]
        
        values = row[categories].tolist()
        values += values[:1]  # Fechar o círculo
        
        ax.plot(angles, values, linewidth=2, label=f'Study {pid}')
        ax.fill(angles, values, alpha=0.25)
    
    # Configurar eixos
    ax.set_theta_offset(np.pi/2)
    ax.set_theta_direction(-1)
    
    # Encurtar rótulos para exibição
    short_labels = [shorten_name(item) for item in categories]
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(short_labels, fontsize=9)
    
    # Adicionar linhas de grade e rótulos
    ax.set_rlabel_position(0)
    plt.yticks([1, 2, 3, 4, 5], ["1", "2", "3", "4", "5"], color="grey", size=7)
    plt.ylim(0, 5)
    
    # Adicionar legenda e título
    plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
    plt.title('SWOT Element Comparison', size=14, y=1.1)
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/radar_comparison.png", dpi=300)
    plt.close()

# 6. Gráfico de sensibilidade do SPS com diferentes alphas
def plot_sps_sensitivity(df):
    # Identificar colunas SPS
    sps_cols = [col for col in df.columns if col.startswith('SPS_alpha')]
    
    if not sps_cols:
        print("Nenhuma coluna SPS_alpha encontrada. Pulando esta visualização.")
        return
    
    # Extrair valores de alpha
    alphas = [float(col.split('_')[-1]) for col in sps_cols]
    
    # Criar figura
    plt.figure(figsize=(10, 6))
    
    # Para cada estudo
    for i, row in df.iterrows():
        # Obter valores SPS para todos os alphas
        sps_values = [row[col] for col in sps_cols]
        
        # Plotar linha
        plt.plot(alphas, sps_values, marker='o', label=f"Paper {row.get('Paper_id', i)}")
    
    # Configurações do gráfico
    plt.xlabel('Alpha Value')
    plt.ylabel('Strategic Priority Score (SPS)')
    plt.title('Sensitivity of SPS to Alpha Parameter')
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.legend(title='Paper ID', bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/sps_sensitivity.png", dpi=300)
    plt.close()

# Gerar todas as visualizações
plot_quadrant_performance(df)
plot_swot_heatmap(df)
create_swot_matrix(df)
plot_strategic_position(df)
plot_radar_chart(df, df['Paper_id'].head(3).tolist())  # Primeiros 3 estudos
plot_sps_sensitivity(df)  # Sensibilidade do SPS

print(f"Visualizações salvas em: {OUTPUT_DIR}")