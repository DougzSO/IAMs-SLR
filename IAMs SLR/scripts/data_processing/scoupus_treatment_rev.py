import pandas as pd
import re
import numpy as np
import chardet
import csv
from collections import Counter

# ==================================================
# CONFIGURAÇÕES INICIAIS
# ==================================================
INPUT_FILE = "scopus_dados_tratados_2.csv"
OUTPUT_FILE = "classificacao_artigos.xlsx"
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
# FUNÇÃO PARA DETECTAR A CODIFICAÇÃO
# ==================================================
def detectar_encoding(caminho_arquivo):
    with open(caminho_arquivo, 'rb') as f:
        resultado = chardet.detect(f.read(100000))
    return resultado['encoding']

# ==================================================
# FUNÇÕES AUXILIARES
# ==================================================
def normalizar_texto(texto):
    if pd.isna(texto) or texto == "":
        return ""
    texto = re.sub(r'[^\w\s]', ' ', str(texto).lower())
    return re.sub(r'\s+', ' ', texto).strip()

def extrair_autor_principal(authors_str):
    if pd.isna(authors_str) or authors_str == "":
        return ""
    
    try:
        # Tentar extrair o nome completo do primeiro autor
        if ';' in authors_str:
            primeiro_autor = authors_str.split(';')[0].strip()
            
            # Padrão: "Sobrenome, Nome" -> "Nome Sobrenome"
            if ',' in primeiro_autor:
                partes = [p.strip() for p in primeiro_autor.split(',', 1)]
                if len(partes) > 1:
                    return f"{partes[1]} {partes[0]}"
            
            return primeiro_autor
        
        return authors_str
    except Exception as e:
        if DEBUG:
            print(f"Erro ao extrair autor: {e}")
        return authors_str.split(';')[0] if ';' in authors_str else authors_str

# ==================================================
# DETECTAR FORMATO E LER ARQUIVO
# ==================================================
try:
    encoding = detectar_encoding(INPUT_FILE)
    print(f"Detectada codificação: {encoding}")
except Exception as e:
    print(f"Erro na detecção de encoding: {e}")
    encoding = 'utf-8-sig'

# Verificar separador
with open(INPUT_FILE, 'r', encoding=encoding) as f:
    linha = f.readline()
    num_tabs = linha.count('\t')
    num_pontovirgula = linha.count(';')
    
    # Determinar separador baseado na contagem
    if num_tabs > num_pontovirgula and num_tabs > 5:
        separador = '\t'
        separador_desc = 'TAB'
    else:
        separador = ';'
        separador_desc = 'PONTO-E-VÍRGULA'

print(f"Usando separador: {separador_desc}")

# Ler o arquivo
try:
    df_original = pd.read_csv(
        INPUT_FILE,
        encoding=encoding,
        dtype=str,
        sep=separador,
        on_bad_lines='warn'
    )
    print(f"Arquivo lido com sucesso! {len(df_original)} registros, {len(df_original.columns)} colunas")
except Exception as e:
    print(f"Erro ao ler arquivo: {e}")
    exit()

# ==================================================
# IDENTIFICAR COLUNAS DINAMICAMENTE
# ==================================================
# Mapear colunas por similaridade
def encontrar_coluna_similar(df, palavras_chave):
    for col in df.columns:
        col_lower = col.lower()
        for palavra in palavras_chave:
            if palavra in col_lower:
                return col
    return None

# Procurar colunas importantes
authors_col = encontrar_coluna_similar(df_original, ['author', 'autores'])
title_col = encontrar_coluna_similar(df_original, ['title', 'título'])
abstract_col = encontrar_coluna_similar(df_original, ['abstract', 'resumo'])
keywords_col = encontrar_coluna_similar(df_original, ['keyword', 'palavras-chave'])

# Criar colunas se necessário
if not authors_col:
    print("Coluna de autores não encontrada. Criando coluna vazia.")
    df_original['Authors'] = ""
    authors_col = 'Authors'
    
if not title_col:
    print("Coluna de título não encontrada. Criando coluna vazia.")
    df_original['Title'] = ""
    title_col = 'Title'
    
if not abstract_col:
    print("Coluna de abstract não encontrada. Criando coluna vazia.")
    df_original['Abstract'] = ""
    abstract_col = 'Abstract'
    
if not keywords_col:
    print("Coluna de keywords não encontrada. Criando coluna vazia.")
    df_original['Keywords'] = ""
    keywords_col = 'Keywords'

print("\nColunas identificadas:")
print(f"- Autores: {authors_col}")
print(f"- Título: {title_col}")
print(f"- Abstract: {abstract_col}")
print(f"- Keywords: {keywords_col}")

# ==================================================
# PREPARAR DADOS
# ==================================================
df_classificacao = pd.DataFrame()
df_classificacao["Índice"] = range(1, len(df_original) + 1)
df_classificacao["Autor Principal"] = df_original[authors_col].apply(extrair_autor_principal)

# Criar campo de análise combinada
df_original['texto_analise'] = (
    df_original[title_col].apply(normalizar_texto) + ' ' +
    df_original[abstract_col].apply(normalizar_texto) + ' ' +
    df_original[keywords_col].apply(normalizar_texto)
)

# ==================================================
# SISTEMA DE CLASSIFICAÇÃO AVANÇADO
# ==================================================
def analisar_termos(texto, termos):
    """Conta ocorrências de termos e calcula pontuação baseada na frequência"""
    contagem = 0
    for termo in termos:
        # Contar todas as ocorrências do termo
        contagem += texto.count(termo)
    
    # Sistema de pontuação baseado na frequência:
    if contagem == 0:
        return 0, contagem
    elif contagem == 1:
        return 0.3, contagem
    elif 2 <= contagem <= 3:
        return 0.6, contagem
    else:
        return 1.0, contagem

# Conjuntos de termos para cada categoria (em minúsculas)
TERMOS = {
    "Relevância Temática": [
        'integrated assessment model', 'iam', 'climate-energy model', 
        'physical climate risk', 'climate risk', 'extreme weather',
        'climate change impact', 'infrastructure vulnerability', 'energy system model',
        'climate-energy policy', 'resilience planning'
    ],
    "Modelo IAM": [
        'integrated assessment model', 'iam', 'energy-economic model',
        'climate-energy model', 'global change model', 'policy analysis model',
        'integrated model', 'energy modeling framework'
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
    resultados = df_original['texto_analise'].apply(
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

# Classificação de relevância baseada em percentis
def classificar_relevancia(pontuacao, valores):
    try:
        if pontuacao >= np.percentile(valores, 90):
            return 5
        elif pontuacao >= np.percentile(valores, 70):
            return 4
        elif pontuacao >= np.percentile(valores, 50):
            return 3
        elif pontuacao >= np.percentile(valores, 30):
            return 2
        else:
            return 1
    except:
        return 1  # Fallback se houver erro

# Aplicar classificação usando distribuição real
pontuacoes = df_classificacao["Pontuação Final"].values
df_classificacao["Relevância (1-5)"] = df_classificacao["Pontuação Final"].apply(
    lambda x: classificar_relevancia(x, pontuacoes)
)

# ==================================================
# GERAR RELATÓRIO FINAL
# ==================================================
# Colunas para exportação
colunas_exportacao = [
    "Índice", "Autor Principal", "Relevância (1-5)", "Pontuação Final"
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
if DEBUG and len(df_original) > 0:
    print("\n===== ESTATÍSTICAS DE CLASSIFICAÇÃO =====")
    print(f"Artigos processados: {len(df_original)}")
    
    print("\nDistribuição de Relevância:")
    print(df_classificacao["Relevância (1-5)"].value_counts().sort_index())
    
    print("\nTop 3 artigos mais relevantes:")
    top3 = df_classificacao.head(3)
    for idx, row in top3.iterrows():
        original_idx = row['Índice'] - 1
        titulo = df_original.iloc[original_idx][title_col]
        print(f"\n[Artigo {row['Índice']}] Relevância {row['Relevância (1-5)']} - Pontuação: {row['Pontuação Final']:.1f}")
        print(f"Autor: {row['Autor Principal']}")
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