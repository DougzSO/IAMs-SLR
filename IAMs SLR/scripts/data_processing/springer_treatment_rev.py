import pandas as pd
import re
import numpy as np
from collections import Counter

# ==================================================
# CONFIGURAÇÕES INICIAIS
# ==================================================
INPUT_FILE = "Springer_Nature_Corrected.xlsx"  # Usar a planilha corrigida
OUTPUT_FILE = "classificacao_artigos_springer.xlsx"
DEBUG = True

# Teoria de classificação baseada em PRISMA 2020 e protocolos de revisão sistemática
PESOS = {
    "Relevância Temática": 0.25,    # Foco em IAMs, riscos físicos e clima
    "Modelo IAM": 0.20,             # Uso de modelos integrados
    "Risco Físico": 0.20,           # Menção a riscos físicos
    "Resolução Espacial": 0.15,     # Detalhamento geográfico
    "Adaptação": 0.10,              # Menção a adaptação
    "Custos": 0.05,                 # Menção a custos
    "Justiça Climática": 0.05       # Aspectos de equidade
}

# ==================================================
# FUNÇÕES AUXILIARES
# ==================================================
def normalizar_texto(texto):
    """Normaliza texto para análise, removendo pontuação e convertendo para minúsculas"""
    if pd.isna(texto) or texto == "":
        return ""
    texto = re.sub(r'[^\w\s]', ' ', str(texto).lower())
    return re.sub(r'\s+', ' ', texto).strip()

def extrair_autor_principal(authors_str):
    """Extrai o primeiro autor da lista de autores do Springer"""
    if pd.isna(authors_str) or authors_str == "":
        return ""
    
    try:
        # No Springer, autores estão separados por vírgula
        if ',' in authors_str:
            primeiro_autor = authors_str.split(',')[0].strip()
            
            # Remover afiliações se presentes (ex: "Autor (Instituição)")
            if '(' in primeiro_autor:
                primeiro_autor = primeiro_autor.split('(')[0].strip()
            
            return primeiro_autor
        
        return authors_str
    except Exception as e:
        if DEBUG:
            print(f"Erro ao extrair autor: {e}")
        return authors_str

# ==================================================
# CARREGAR DADOS DO SPRINGER
# ==================================================
print("Carregando dados do Springer Nature...")
try:
    df_springer = pd.read_excel(INPUT_FILE)
    print(f"Arquivo carregado com sucesso! {len(df_springer)} registros")
    
    # Verificar colunas disponíveis
    print("\nColunas disponíveis:")
    print(df_springer.columns.tolist())
    
except Exception as e:
    print(f"Erro ao carregar arquivo: {e}")
    exit()

# ==================================================
# MAPEAR COLUNAS ESPECÍFICAS DO SPRINGER
# ==================================================
COLUNAS_SPRINGER = {
    "authors_col": "Authors",
    "title_col": "Title",
    "journal_col": "Journal/Book",
    "doi_col": "DOI",
    "doc_type_col": "Document Type"
}

# Verificar se as colunas existem
for col_name, col_value in COLUNAS_SPRINGER.items():
    if col_value not in df_springer.columns:
        print(f"Aviso: Coluna '{col_value}' não encontrada. Usando alternativa...")
        # Tentar encontrar coluna similar
        for col in df_springer.columns:
            if col_value.lower() in col.lower():
                COLUNAS_SPRINGER[col_name] = col
                print(f"  - Usando coluna alternativa: {col}")
                break

# ==================================================
# PREPARAR DADOS PARA CLASSIFICAÇÃO
# ==================================================
df_classificacao = pd.DataFrame()
df_classificacao["Índice"] = range(1, len(df_springer) + 1)
df_classificacao["Autor Principal"] = df_springer[COLUNAS_SPRINGER["authors_col"]].apply(extrair_autor_principal)

# Criar campo de análise combinada (usando título e periódico)
df_springer['texto_analise'] = (
    df_springer[COLUNAS_SPRINGER["title_col"]].apply(normalizar_texto) + ' ' +
    df_springer[COLUNAS_SPRINGER["journal_col"]].apply(normalizar_texto)
)

# Adicionar DOI para referência
df_classificacao["DOI"] = df_springer[COLUNAS_SPRINGER["doi_col"]]
df_classificacao["Tipo Documento"] = df_springer[COLUNAS_SPRINGER["doc_type_col"]]

# ==================================================
# SISTEMA DE CLASSIFICAÇÃO AVANÇADO
# ==================================================
def analisar_termos(texto, termos):
    """Conta ocorrências de termos e calcula pontuação baseada na frequência"""
    contagem = 0
    for termo in termos:
        # Usar busca por palavra inteira para evitar falsos positivos
        padrao = r'\b' + re.escape(termo) + r'\b'
        ocorrencias = len(re.findall(padrao, texto))
        contagem += ocorrencias
    
    # Sistema de pontuação baseado na frequência:
    if contagem == 0:
        return 0, contagem
    elif contagem == 1:
        return 0.4, contagem  # Aumentado para compensar menos texto
    elif 2 <= contagem <= 3:
        return 0.7, contagem
    else:
        return 1.0, contagem

# Conjuntos de termos para cada categoria (em minúsculas)
TERMOS = {
    "Relevância Temática": [
        'integrated assessment model', 'iam', 'climate model', 
        'physical climate risk', 'climate risk', 'extreme weather',
        'climate change impact', 'infrastructure vulnerability', 'energy system',
        'climate policy', 'resilience planning', 'climate adaptation'
    ],
    "Modelo IAM": [
        'integrated assessment model', 'iam', 'energy-economic model',
        'climate-energy model', 'global change model', 'policy analysis model',
        'integrated model', 'modeling framework'
    ],
    "Risco Físico": [
        'physical risk', 'direct risk', 'extreme event', 'natural disaster',
        'flood', 'drought', 'heatwave', 'storm', 'hurricane', 'wildfire',
        'sea level rise', 'physical damage', 'geospatial', 'cascading risk',
        'systemic risk', 'infrastructure vulnerability'
    ],
    "Resolução Espacial": [
        'spatial resolution', 'geospatial', 'local scale', 'regional scale',
        'global scale', 'city level', 'urban', 'municipal', 'substation',
        'power plant', 'infrastructure mapping', 'geographic information',
        'spatial explicit', 'geolocated', 'regional analysis'
    ],
    "Adaptação": [
        'adaptation', 'resilience', 'adaptive capacity', 'climate adaptation',
        'adaptation strategy', 'adaptation planning', 'resilience planning',
        'adaptation measure', 'adaptive management'
    ],
    "Custos": [
        'adaptation cost', 'cost of adaptation', 'cost-benefit', 'economic assessment', 
        'financial cost', 'investment cost', 'cost-effectiveness',
        'adaptation funding', 'adaptation finance', 'cost analysis'
    ],
    "Justiça Climática": [
        'climate justice', 'energy justice', 'equity', 'vulnerable group',
        'social equity', 'distributive justice', 'climate equity',
        'disproportionate impact', 'energy poverty', 'equitable transition'
    ]
}

# ==================================================
# APLICAR CLASSIFICAÇÃO
# ==================================================
print("\nIniciando classificação automática...")
for criterio, termos in TERMOS.items():
    print(f"  Processando: {criterio}")
    
    # Aplicar análise de termos
    resultados = df_springer['texto_analise'].apply(
        lambda texto: analisar_termos(texto, termos)
    )
    
    # Adicionar ao DataFrame
    df_classificacao[f"{criterio}_Pontuação"] = [r[0] for r in resultados]
    df_classificacao[f"{criterio}_Contagem"] = [r[1] for r in resultados]

# ==================================================
# CALCULAR PONTUAÇÃO FINAL E RELEVÂNCIA
# ==================================================
df_classificacao["Pontuação Final"] = 0
for criterio, peso in PESOS.items():
    df_classificacao["Pontuação Final"] += df_classificacao[f"{criterio}_Pontuação"] * peso * 100

# Classificação de relevância adaptada para menos texto disponível
def classificar_relevancia(pontuacao, valores):
    try:
        if pontuacao >= 70:
            return 5
        elif pontuacao >= 50:
            return 4
        elif pontuacao >= 30:
            return 3
        elif pontuacao >= 15:
            return 2
        else:
            return 1
    except:
        return 1

df_classificacao["Relevância (1-5)"] = df_classificacao["Pontuação Final"].apply(
    lambda x: classificar_relevancia(x, None)  # Não usamos percentis por ter menos dados
)

# ==================================================
# GERAR RELATÓRIO FINAL
# ==================================================
# Colunas para exportação
colunas_exportacao = [
    "Índice", "DOI", "Autor Principal", "Relevância (1-5)", "Pontuação Final", "Tipo Documento"
]

# Adicionar colunas de contagem
for criterio in TERMOS.keys():
    colunas_exportacao.append(f"{criterio}_Contagem")

# Ordenar por relevância
df_classificacao = df_classificacao.sort_values(
    by=["Relevância (1-5)", "Pontuação Final"], 
    ascending=[False, False]
)

# Salvar resultado
df_classificacao[colunas_exportacao].to_excel(OUTPUT_FILE, index=False)

print("\n" + "="*50)
print("Processo concluído com sucesso!")
print(f"Arquivo gerado: {OUTPUT_FILE}")
print("="*50)

# Relatório estatístico
if DEBUG and len(df_springer) > 0:
    print("\n===== ESTATÍSTICAS DE CLASSIFICAÇÃO =====")
    print(f"Artigos processados: {len(df_springer)}")
    
    print("\nDistribuição de Relevância:")
    print(df_classificacao["Relevância (1-5)"].value_counts().sort_index())
    
    print("\nTop 3 artigos mais relevantes:")
    top3 = df_classificacao.head(3)
    for idx, row in top3.iterrows():
        original_idx = row['Índice'] - 1
        titulo = df_springer.iloc[original_idx][COLUNAS_SPRINGER["title_col"]]
        print(f"\n[Artigo {row['Índice']}] Relevância {row['Relevância (1-5)']} - Pontuação: {row['Pontuação Final']:.1f}")
        print(f"Autor: {row['Autor Principal']}")
        print(f"DOI: {row['DOI']}")
        print(f"Título: {str(titulo)[:80]}...")
        
        # Mostrar contagens detalhadas
        print("Termos encontrados:")
        for criterio in TERMOS.keys():
            contagem = row[f"{criterio}_Contagem"]
            if contagem > 0:
                print(f"- {criterio}: {contagem} termos")
    
    print("\nResumo de contagens:")
    for criterio in TERMOS.keys():
        media = df_classificacao[f"{criterio}_Contagem"].mean()
        maximo = df_classificacao[f"{criterio}_Contagem"].max()
        print(f"- {criterio}: Média={media:.1f}, Máx={maximo}")