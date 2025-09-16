import re
import pandas as pd
from collections import defaultdict

METRIC_KEYWORDS = {
    "revenue": ["revenue", "total revenue", "sales", "net sales"],
    "gross_profit": ["gross profit", "gross income"],
    "operating_income": ["operating income", "operating profit", "ebit"],
    "net_income": ["net income", "profit for the period", "net earnings"],
    "assets": ["total assets"],
    "liabilities": ["total liabilities"],
    "cash_from_ops": ["cash from operating", "net cash provided by operating activities"]
}

def _find_number_in_text(text):
    vals = []
    for m in re.finditer(r'[-+]?\d[\d,]*\.?\d*', text.replace('—','-')):
        s = m.group(0).replace(',','')
        try:
            vals.append(float(s))
        except:
            pass
    return vals

def extract_key_metrics(all_text_blocks):
    if isinstance(all_text_blocks, list):
        combined = "\n\n".join(all_text_blocks)
    else:
        combined = all_text_blocks
    out = defaultdict(list)
    lower = combined.lower()
    for metric, keys in METRIC_KEYWORDS.items():
        for k in keys:
            idx = lower.find(k)
            if idx != -1:
                window = combined[idx: idx + 300]
                nums = _find_number_in_text(window)
                if nums:
                    out[metric].extend(nums[:3])
    table_rows = []
    for m in METRIC_KEYWORDS.keys():
        table_rows.append({"metric": m, "values_detected": out.get(m, [])})
    return pd.DataFrame(table_rows)

def pretty_print_tables(tables, st=None):
    import streamlit as stlib
    target = st or stlib
    for t in tables[:5]:
        label = t.get("page") or t.get("sheet") or "table"
        target.write(f"**{label}**")
        try:
            df = t["df"]
            target.dataframe(df.head(10))
        except Exception as e:
            target.write("Unable to display table")
