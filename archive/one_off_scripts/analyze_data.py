import pdfplumber
import pandas as pd
from pathlib import Path

# Get project root
project_root = Path(__file__).resolve().parent.parent.parent

# Read System Analysis PDF
pdf_file = project_root / 'docs' / 'pdfs'
print('='*60)
print('SYSTEM ANALYSIS & DESIGN')
print('='*60)
try:
    with pdfplumber.open(str(pdf_file)) as pdf:
        print(f'Total pages: {len(pdf.pages)}\n')
        for i, page in enumerate(pdf.pages[:2]):
            text = page.extract_text()
            if text:
                print(f'--- PAGE {i+1} ---')
                print(text[:1000])
                print()
except Exception as e:
    print(f'Error: {e}')

# Analyze CSV data
print('\n' + '='*60)
print('CSV DATA ANALYSIS')
print('='*60)
csv_file = project_root / 'data' / 'student_bigdata.csv'
df = pd.read_csv(str(csv_file))
print(f'Shape: {df.shape}')
print(f'\nColumns: {list(df.columns)}')
print(f'\nFirst few rows:')
print(df.head(10))
print(f'\nData types:\n{df.dtypes}')
print(f'\nMissing values:\n{df.isnull().sum()}')
print(f'\nBasic statistics:\n{df.describe()}')
