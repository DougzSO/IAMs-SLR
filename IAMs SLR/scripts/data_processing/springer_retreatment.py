import pandas as pd
import numpy as np
import re
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils.dataframe import dataframe_to_rows

def fix_encoding(text):
    """Correção aprimorada de problemas de encoding"""
    if not isinstance(text, str):
        return text
        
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
    for wrong, correct in replacements.items():
        text = re.sub(wrong, correct, text)
    return text

def repair_title_journal(row):
    """Corrige problemas onde título e periódico estão misturados"""
    # Caso 1: Título vazio e Journal longo (como na linha 5)
    if pd.isna(row['Title']) and isinstance(row['Journal/Book'], str) and len(row['Journal/Book']) > 50:
        parts = row['Journal/Book'].split(',')
        if len(parts) > 1:
            return parts[0], ','.join(parts[1:])
        return row['Journal/Book'], np.nan
    
    # Caso 2: Título curto e Journal longo (como na linha 14)
    if isinstance(row['Title'], str) and isinstance(row['Journal/Book'], str):
        if len(row['Title']) < 20 and len(row['Journal/Book']) > 30:
            return row['Journal/Book'], row['Title']
    
    # Caso 3: Título contém parte do periódico (como na linha 6)
    if isinstance(row['Title'], str) and ',"' in row['Title']:
        parts = row['Title'].split('",')
        if len(parts) > 1:
            return parts[0] + '"', parts[1]
    
    return row['Title'], row['Journal/Book']

def repair_authors(authors_str):
    """Corrige problemas na coluna de autores"""
    if not isinstance(authors_str, str) or not authors_str.strip():
        return np.nan, np.nan, np.nan, np.nan
    
    # Padrão comum: nomes colados sem separação
    if ',' not in authors_str and not any(c in authors_str for c in [';', '.']):
        # Tentar separar por transição de maiúsculas
        separated = re.sub(r'([a-z])([A-Z])', r'\1|\2', authors_str)
        authors = [a.strip() for a in separated.split('|') if a.strip()]
    else:
        # Usar separadores comuns
        if ',' in authors_str:
            authors = [a.strip() for a in authors_str.split(',')]
        elif ';' in authors_str:
            authors = [a.strip() for a in authors_str.split(';')]
        else:
            authors = [authors_str.strip()]
    
    # Filtrar autores vazios
    authors = [a for a in authors if a and len(a) > 2]
    
    if not authors:
        return np.nan, np.nan, np.nan, np.nan
    
    first_author = authors[0]
    last_author = authors[-1] if len(authors) > 1 else np.nan
    author_count = len(authors)
    authors_corrected = ', '.join(authors)
    
    return first_author, last_author, author_count, authors_corrected

def validate_and_repair_row(row):
    """Função principal para reparar uma linha do DataFrame"""
    # Etapa 1: Corrigir encoding em todas as colunas textuais
    for col in ['Title', 'Journal/Book', 'Series', 'Authors', 'DOI', 'URL']:
        if pd.notna(row[col]):
            row[col] = fix_encoding(str(row[col]))
    
    # Etapa 2: Corrigir título e periódico
    row['Title'], row['Journal/Book'] = repair_title_journal(row)
    
    # Etapa 3: Corrigir autores
    if pd.notna(row['Authors']):
        (row['First Author'], 
         row['Last Author'], 
         row['Author Count'],
         row['Authors']) = repair_authors(row['Authors'])
    
    # Etapa 4: Corrigir campos vazios
    for col in ['Volume', 'Issue', 'Series']:
        if pd.isna(row[col]) or row[col] == '':
            row[col] = np.nan
    
    # Etapa 5: Validar DOI e URL
    if pd.notna(row['DOI']):
        if not re.match(r'^10\.', str(row['DOI'])):
            # Provavelmente não é um DOI válido
            if pd.isna(row['URL']) and re.match(r'^https?://', str(row['DOI'])):
                row['URL'] = row['DOI']
                row['DOI'] = np.nan
    
    return row

def format_excel_sheet(sheet, df):
    """Formatar a planilha Excel"""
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

# Carregar a planilha problemática
input_file = 'Springer_Nature_Processed.xlsx'
output_file = 'Springer_Nature_Corrected.xlsx'

try:
    df = pd.read_excel(input_file)
    print(f"Arquivo carregado com {len(df)} registros")
    
    # Aplicar correções
    df = df.apply(validate_and_repair_row, axis=1)
    
    # Reordenar colunas
    final_columns = [
        'Title', 'Journal/Book', 'Series', 'Volume', 'Issue', 'Year',
        'First Author', 'Last Author', 'Author Count', 'Authors',
        'DOI', 'URL', 'Document Type'
    ]
    df = df[final_columns]
    
    # Exportar corrigido
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Articles')
        workbook = writer.book
        worksheet = writer.sheets['Articles']
        format_excel_sheet(worksheet, df)
    
    print(f"Correções aplicadas! Arquivo salvo como: {output_file}")
    print("Por favor, valide os seguintes registros problemáticos:")
    print("- Linha 5: 'Climate Bailout'")
    print("- Linha 6: 'Financing a sustainable future'")
    print("- Linha 10: 'Nigeria's Climate Change Act'")
    print("- Linha 14: 'evaluation and implications...'")

except Exception as e:
    print(f"Erro durante o processamento: {e}")