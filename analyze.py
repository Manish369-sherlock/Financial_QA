import pandas as pd
import sys, json
from pathlib import Path

def analyze_financials(xlsx_path):
    xlsx = pd.ExcelFile(xlsx_path)
    income = xlsx.parse("Income Statement")
    # find Revenue row
    rev_row = income[income['Item'].str.lower().str.contains('revenue')]
    if rev_row.empty:
        raise ValueError("Revenue row not found in Income Statement")
    rev_2023 = float(rev_row['2023'].values[0])
    rev_2022 = float(rev_row['2022'].values[0])
    yoy_growth = (rev_2023 - rev_2022) / rev_2022
    # Net income
    ni_row = income[income['Item'].str.lower().str.contains('net income')]
    ni_2023 = float(ni_row['2023'].values[0])
    ni_2022 = float(ni_row['2022'].values[0])
    roa = None
    # basic ROA = Net Income / Total Assets (from Balance Sheet for 2023)
    bs = xlsx.parse("Balance Sheet")
    ta_row = bs[bs['Item'].str.lower().str.contains('total assets')]
    if not ta_row.empty:
        ta_2023 = float(ta_row['2023'].values[0])
        roa = ni_2023 / ta_2023 if ta_2023 != 0 else None
    out = {
        'revenue_2023': rev_2023,
        'revenue_2022': rev_2022,
        'revenue_yoy_growth_pct': round(yoy_growth*100,2),
        'net_income_2023': ni_2023,
        'net_income_2022': ni_2022,
        'roa_2023': round(roa,4) if roa is not None else None
    }
    return out

if __name__ == '__main__':
    sample = Path(__file__).parent / 'example_docs' / 'sample_financials.xlsx'
    res = analyze_financials(sample)
    print(json.dumps(res, indent=2))
