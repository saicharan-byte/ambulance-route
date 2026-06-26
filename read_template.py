from docx import Document
doc = Document(r'Y25 Capstone Project Report - Template.docx')
print('=== TABLES ===')
for i, table in enumerate(doc.tables):
    print(f'Table {i}: {len(table.rows)} rows x {len(table.columns)} cols')
    for j, row in enumerate(table.rows):
        cells = [cell.text.strip()[:40] for cell in row.cells]
        print(f'  Row {j}: {cells}')

print('\n=== ALL PARAGRAPHS (full dump) ===')
for i, para in enumerate(doc.paragraphs):
    txt = para.text.strip()
    style = para.style.name if para.style else 'None'
    alignment = para.alignment
    print(f'P[{i}] Style={style}, Align={alignment}: "{txt[:150]}"')
