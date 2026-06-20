import pdfplumber
import pandas as pd

# Read System Analysis PDF
pdf_file = r'D:\Project\pdfs\System_Analysis&Design.pdf'
print('='*60)
print('SYSTEM ANALYSIS & DESIGN')
print('='*60)
try:
    with pdfplumber.open(pdf_file) as pdf:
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
df = pd.read_csv(r'D:\Project\data\student_bigdata.csv')
print(f'Shape: {df.shape}')
print(f'\nColumns: {list(df.columns)}')
print(f'\nFirst few rows:')
print(df.head(10))
print(f'\nData types:\n{df.dtypes}')
print(f'\nMissing values:\n{df.isnull().sum()}')
print(f'\nBasic statistics:\n{df.describe()}')
