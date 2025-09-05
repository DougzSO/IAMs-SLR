import pandas as pd
import re
import csv

# 1. Inspecionar e carregar dados Scopus
print("Processando Scopus...")
scopus_data = []
with open('scopus_dados_tratados_2.csv', 'r', encoding='utf-8-sig') as f:
    # Determinar delimitador
    first_line = f.readline().strip()
    
    # Verificar se é uma única coluna ou múltiplas
    if ';' in first_line:
        delimiter = ';'
    elif '\t' in first_line:
        delimiter = '\t'
    else:
        delimiter = ','
    
    # Voltar ao início
    f.seek(0)
    reader = csv.reader(f, delimiter=delimiter)
    
    # Obter cabeçalho
    header = next(reader)
    print("Cabeçalho Scopus:", header)
    
    # Identificar índices das colunas necessárias
    title_idx = next((i for i, col in enumerate(header) if 'title' in col.lower()), None)
    year_idx = next((i for i, col in enumerate(header) if 'year' in col.lower()), None)
    doi_idx = next((i for i, col in enumerate(header) if 'doi' in col.lower()), None)
    
    print(f"Índices identificados: Título={title_idx}, Ano={year_idx}, DOI={doi_idx}")
    
    # Carregar dados
    for row in reader:
        title = row[title_idx] if title_idx is not None and len(row) > title_idx else ""
        year = row[year_idx] if year_idx is not None and len(row) > year_idx else ""
        doi = row[doi_idx] if doi_idx is not None and len(row) > doi_idx else ""
        scopus_data.append([title, year, doi])

# Criar DataFrame Scopus
scopus = pd.DataFrame(scopus_data, columns=['Title', 'Year', 'DOI'])
print(f"Scopus carregado com {len(scopus)} registros")

# 2. Carregar Springer
print("\nProcessando Springer...")
springer = pd.read_excel('springer/Springer_Nature_Corrected.xlsx')
print("Cabeçalho Springer:", springer.columns.tolist())

# Selecionar colunas necessárias
springer = springer[['Title', 'Year', 'DOI']]
print(f"Springer carregado com {len(springer)} registros")

# 3. Pré-processamento
def clean_text(text):
    if pd.isna(text):
        return ""
    text = str(text).lower().strip()
    text = re.sub(r'[^\w\s]', '', text)  # Remove pontuação
    text = re.sub(r'\s+', ' ', text)      # Normaliza espaços
    return text

# Scopus
scopus['DOI_clean'] = scopus['DOI'].apply(lambda x: str(x).strip().lower() if pd.notna(x) else '')
scopus['Title_clean'] = scopus['Title'].apply(clean_text)
scopus['Year'] = pd.to_numeric(scopus['Year'], errors='coerce').fillna(0).astype(int)

# Springer
springer['DOI_clean'] = springer['DOI'].apply(lambda x: str(x).strip().lower() if pd.notna(x) else '')
springer['Title_clean'] = springer['Title'].apply(clean_text)
springer['Year'] = pd.to_numeric(springer['Year'], errors='coerce').fillna(0).astype(int)

# 4. Encontrar duplicatas
print("\nProcurando duplicatas...")

# Por DOI
doi_duplicates = scopus[scopus['DOI_clean'] != ''].merge(
    springer[springer['DOI_clean'] != ''],
    on='DOI_clean',
    suffixes=('_scopus', '_springer')
)
print(f"Duplicatas por DOI: {len(doi_duplicates)}")

# Por título e ano (apenas não pareados)
non_doi_scopus = scopus[~scopus.index.isin(doi_duplicates.index)]
non_doi_springer = springer[~springer.index.isin(doi_duplicates.index)]

title_duplicates = non_doi_scopus.merge(
    non_doi_springer,
    left_on=['Title_clean', 'Year'],
    right_on=['Title_clean', 'Year'],
    suffixes=('_scopus', '_springer')
)
print(f"Duplicatas por título/ano: {len(title_duplicates)}")

# Combinar resultados
all_duplicates = pd.concat([doi_duplicates, title_duplicates])
print(f"Total de duplicatas encontradas: {len(all_duplicates)}")

# 5. Salvar resultados
if not all_duplicates.empty:
    # Relatório simplificado
    report = pd.DataFrame({
        'Título Scopus': all_duplicates['Title_scopus'],
        'Título Springer': all_duplicates['Title_springer'],
        'DOI': all_duplicates['DOI_clean'],
        'Ano': all_duplicates['Year'],
        'Tipo de Correspondência': ['DOI' if d != '' else 'Título/Ano' for d in all_duplicates['DOI_clean']]
    })
    
    report.to_csv('artigos_duplicados.csv', index=False)
    print("\nRelatório de duplicatas salvo em 'artigos_duplicados.csv'")
else:
    print("\nNenhum artigo duplicado encontrado")

# 6. Adicionar flags nas bases originais
scopus['is_duplicate'] = scopus.index.isin(all_duplicates.index)
springer['is_duplicate'] = springer.index.isin(all_duplicates.index)

scopus.to_csv('scopus_com_flags.csv', index=False)
springer.to_excel('springer_com_flags.xlsx', index=False)
print("Bases originais salvas com flags de duplicata")