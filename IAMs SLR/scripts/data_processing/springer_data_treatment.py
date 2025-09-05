import pandas as pd
import numpy as np
import re
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils.dataframe import dataframe_to_rows

# Função aprimorada para corrigir problemas de encoding
def fix_encoding(text):
    replacements = {
        r'Ã¡': 'á', r'Ã©': 'é', r'Ã­': 'í', r'Ã³': 'ó', r'Ãº': 'ú',
        r'Ã£': 'ã', r'Ãµ': 'õ', r'Ã¢': 'â', r'Ãª': 'ê', r'Ã§': 'ç',
        r'Ã ': 'à', r'Ã¤': 'ä', r'Ã¶': 'ö', r'Ã¼': 'ü', r'Ã±': 'ñ',
        r'â€™': "'", r'â€“': '–', r'â€œ': '"', r'â€': '"', 
        r'â€˜': "'", r'â€¢': '•', r'â€¦': '...', r'Ã®': 'î', 
        r'Ã»': 'û', r'Ã¨': 'è', r'Ã¬': 'ì', r'Ã¹': 'ù', r'Ã¯': 'ï',
        r'Ã´': 'ô', r'Ã¦': 'æ', r'Å¡': 'š', r'Ã½': 'ý', r'Ã¾': 'þ',
        r'Ã¿': 'ÿ', r'Ã†': 'Æ', r'Ã‰': 'É', r'â€': '—', r'Â': ''
    }
    if isinstance(text, str):
        for wrong, correct in replacements.items():
            text = re.sub(wrong, correct, text)
    return text

# Função para processar linhas CSV complexas
def parse_csv_line(line):
    fields = []
    current_field = []
    in_quotes = False
    escape_next = False
    
    for i, char in enumerate(line):
        if escape_next:
            current_field.append(char)
            escape_next = False
            continue
            
        if char == '"':
            if in_quotes and i+1 < len(line) and line[i+1] == '"':
                # Aspas duplas dentro de campo entre aspas
                escape_next = True
            else:
                # Toggle do estado de aspas
                in_quotes = not in_quotes
        elif char == ',' and not in_quotes:
            # Fim do campo
            fields.append(''.join(current_field).strip())
            current_field = []
        else:
            current_field.append(char)
    
    # Adicionar o último campo
    fields.append(''.join(current_field).strip())
    
    # Garantir 10 campos
    if len(fields) < 10:
        fields += [''] * (10 - len(fields))
    elif len(fields) > 10:
        # Combinar campos extras no último campo
        fields[9] = ','.join(fields[9:])
        fields = fields[:10]
    
    return fields

# Carregar e processar o arquivo CSV
def load_and_process_csv(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Processar cabeçalho
    header = parse_csv_line(lines[0].strip())
    
    # Processar cada linha
    processed_data = []
    for i, line in enumerate(lines[1:]):
        line = line.strip()
        if not line:
            continue
            
        try:
            fields = parse_csv_line(line)
            
            # Validar estrutura básica
            if len(fields) != 10:
                print(f"Aviso: Linha {i+2} tem {len(fields)} campos. Corrigindo...")
                if len(fields) < 10:
                    fields += [''] * (10 - len(fields))
                else:
                    fields = fields[:10]
            
            # Aplicar correção de encoding
            for j in [0, 1, 2, 6]:  # Índices de campos textuais
                if j < len(fields):
                    fields[j] = fix_encoding(fields[j])
            
            processed_data.append(fields)
        except Exception as e:
            print(f"Erro na linha {i+2}: {e}")
            print(f"Conteúdo: {line}")
    
    return pd.DataFrame(processed_data, columns=header)

# Carregar dados
try:
    df = load_and_process_csv('springer_dados.csv')
    print(f"CSV carregado com {len(df)} registros")
except Exception as e:
    print(f"Erro fatal ao processar arquivo: {e}")
    exit()

# Função para separar autores
def process_authors(author_str):
    if not isinstance(author_str, str) or not author_str.strip():
        return np.nan, np.nan, np.nan
    
    # Tentar detectar padrões de separação
    if ',' in author_str:
        authors = [a.strip() for a in author_str.split(',')]
    elif ';' in author_str:
        authors = [a.strip() for a in author_str.split(';')]
    else:
        # Tentar separar quando há transição de minúscula para maiúscula
        authors = []
        current = []
        text = author_str.strip()
        
        for i, char in enumerate(text):
            if i > 0 and char.isupper() and text[i-1].islower():
                authors.append(''.join(current).strip())
                current = [char]
            else:
                current.append(char)
        
        if current:
            authors.append(''.join(current).strip())
    
    # Se ainda tiver apenas 1 autor, aceitar como está
    if len(authors) == 0:
        return np.nan, np.nan, np.nan
    
    # Primeiro autor
    first_author = authors[0]
    
    # Último autor (diferente do primeiro se houver múltiplos)
    last_author = authors[-1] if len(authors) > 1 else np.nan
    
    # Número de autores
    n_authors = len(authors)
    
    return first_author, last_author, n_authors

# Aplicar processamento de autores
author_data = df['Authors'].apply(process_authors)
df[['First Author', 'Last Author', 'Author Count']] = pd.DataFrame(
    author_data.tolist(), 
    index=df.index
)

# Renomear e reorganizar colunas
column_mapping = {
    'Item Title': 'Title',
    'Publication Title': 'Journal/Book',
    'Book Series Title': 'Series',
    'Journal Volume': 'Volume',
    'Journal Issue': 'Issue',
    'Publication Year': 'Year',
    'Item DOI': 'DOI',
    'Content Type': 'Document Type'
}

# Criar lista final de colunas
final_columns = [
    'Title', 'Journal/Book', 'Series', 'Volume', 'Issue', 'Year',
    'First Author', 'Last Author', 'Author Count', 'Authors',
    'DOI', 'URL', 'Document Type'
]

# Renomear colunas existentes
df = df.rename(columns=column_mapping)

# Adicionar colunas ausentes
for col in final_columns:
    if col not in df.columns:
        df[col] = np.nan

# Reordenar colunas
df = df[final_columns]

# Função para validar e corrigir títulos
def validate_title(row):
    title = row['Title']
    journal = row['Journal/Book']
    
    # Se o título for muito curto e o journal longo, pode estar invertido
    if isinstance(title, str) and isinstance(journal, str):
        if len(title) < 20 and len(journal) > 50:
            # Possível inversão
            return journal, title
        elif any(term in title for term in ['http://', 'https://', 'doi.org', 'DOI:']):
            # Informação de DOI/URL no lugar errado
            return journal, title
    
    return title, journal

# Aplicar validação de título
title_journal_pairs = df.apply(validate_title, axis=1)
df['Title'], df['Journal/Book'] = zip(*title_journal_pairs)

# Função para formatar Excel
def format_excel_sheet(sheet, df):
    # Adicionar cabeçalhos
    for col_idx, column in enumerate(df.columns, 1):
        sheet.cell(row=1, column=col_idx, value=column)
        sheet.cell(row=1, column=col_idx).font = Font(bold=True)
    
    # Adicionar dados
    for row_idx, row in enumerate(dataframe_to_rows(df, index=False, header=False), 2):
        for col_idx, value in enumerate(row, 1):
            sheet.cell(row=row_idx, column=col_idx, value=value)
    
    # Autoajustar colunas
    for column in sheet.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        adjusted_width = min((max_length + 2) * 1.2, 100)  # Limitar a 100 caracteres
        sheet.column_dimensions[column_letter].width = adjusted_width

# Exportar para Excel formatado
output_file = 'Springer_Nature_Processed.xlsx'
with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    df.to_excel(writer, index=False, sheet_name='Articles')
    workbook = writer.book
    worksheet = writer.sheets['Articles']
    format_excel_sheet(worksheet, df)

print(f"Processamento concluído! Arquivo salvo como: {output_file}")
print(f"Total de registros processados: {len(df)}")
print("\nDicas para validação:")
print("- Verifique a coluna 'Title' para artigos com títulos muito curtos")
print("- Confira a coluna 'Authors' para separação adequada")
print("- Valide URLs e DOIs para garantir integridade")