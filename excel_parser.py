import pandas as pd
from typing import List, Tuple

def extract_from_excel(file_obj):
    # read all sheets
    file_obj.seek(0)
    xls = pd.ExcelFile(file_obj)
    text_chunks = []
    tables = []
    for sheet in xls.sheet_names:
        df = xls.parse(sheet, header=None)
        # convert to text block
        text_chunks.append(f"SHEET: {sheet}\n" + df.fillna('').astype(str).to_csv(sep='\t', index=False, header=False))
        tables.append({"sheet": sheet, "df": df})
    return text_chunks, tables
