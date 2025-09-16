import os
from pathlib import Path
import pytest
import pandas as pd
from pdf_parser import extract_from_pdf
from excel_parser import extract_from_excel
from processor import extract_key_metrics

SAMPLE_XLSX = Path(__file__).parent.parent / 'example_docs' / 'sample_financials.xlsx'

def test_excel_extraction():
    text_chunks, tables = extract_from_excel(open(SAMPLE_XLSX, 'rb'))
    # expect 3 tables (sheets)
    assert len(tables) == 3
    # ensure Income Statement text contains 'Revenue'
    combined = '\n'.join(text_chunks)
    assert 'Revenue' in combined or 'revenue' in combined.lower()

def test_metric_extraction():
    text_chunks, _ = extract_from_excel(open(SAMPLE_XLSX, 'rb'))
    df = extract_key_metrics(text_chunks)
    # DataFrame should contain at least a 'revenue' row
    assert any(df['metric'] == 'revenue')
