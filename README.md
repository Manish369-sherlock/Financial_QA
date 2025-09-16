# Financial Document Q&A Assistant

Simple local Streamlit app to upload financial PDFs/Excel and ask natural-language questions
about financial metrics (revenue, net income, cash flow, etc.). This project is intended for
local use with Ollama (optional) to run a local LLM for generation.

## Contents
- `app.py` - Streamlit application front-end
- `pdf_parser.py` - PDF text & table extraction (pdfplumber + camelot)
- `excel_parser.py` - Excel sheet extraction (pandas)
- `processor.py` - Heuristic extraction of common financial metrics and table helpers
- `rag.py` - Embeddings (sentence-transformers) + FAISS retrieval + Ollama call
- `requirements.txt` - Python dependencies
- `example_docs/` - (optional) place example PDFs/XLSX files here

## Quick start (local)

1. Clone repo or unzip the package:
   ```
   unzip financial-qa.zip
   cd financial-qa
   ```

2. Create virtual environment and install dependencies:
   ```
   python -m venv .venv
   source .venv/bin/activate    # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. (Optional) Start Ollama locally and ensure you have a model loaded. Default app sidebar points to:
   `http://localhost:11434`. If you do not use Ollama, the app falls back to a retrieval-only preview.

4. Run Streamlit:
   ```
   streamlit run app.py
   ```

5. Upload PDF(s) or Excel files and ask questions in the UI.

## Notes & caveats
- Camelot requires system dependencies (Ghostscript, Tk, etc.) for PDF table extraction.
- This project uses in-memory FAISS index and sentence-transformers embeddings - suitable for small to medium documents.
- Adjust the Ollama API call or model name in `rag.py` to match your local Ollama setup.
- If you upload scanned PDFs, you may need to OCR them (not included).

## 4-day plan (brief)
- Day 1: UI + basic parsing
- Day 2: Table extraction + metric heuristics
- Day 3: Embeddings + FAISS + RAG + Ollama
- Day 4: Polish, test, push to GitHub


## Included sample data & tests

- `example_docs/sample_financials.xlsx` — sample Income Statement, Balance Sheet, Cash Flow for 2022 & 2023.
- `example_docs/sample_financials.db` — small SQLite DB with a few metric rows for testing/demo.
- `analyze.py` — simple analysis script that prints YoY revenue growth, net income, and ROA for 2023.
- `tests/test_parsing.py` — pytest tests that validate Excel parsing and metric extraction.

## Run tests
Install dev/test dependencies (pytest) and run:
```bash
pip install pytest
pytest -q
```

## Run sample analysis
```bash
python analyze.py
```
