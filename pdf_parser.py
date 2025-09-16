import pdfplumber
import io
import camelot
import tempfile
from typing import List, Tuple

def extract_from_pdf(file_obj) -> (List[str], List[dict]):
    """
    Returns: (text_chunks, tables)
    text_chunks: list of strings (chunked text)
    tables: list of dicts {page: int, df: pandas.DataFrame}
    """
    text = ""
    tables = []
    # pdfplumber for text
    # pdfplumber can accept a bytes buffer; ensure file_obj is seekable
    file_obj.seek(0)
    with pdfplumber.open(file_obj) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text() or ""
            text += f"\n\nPAGE_{i+1}\n" + page_text

    # Camelot expects a file path; save temporarily
    try:
        tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
        tmp.write(file_obj.getbuffer())
        tmp.flush()
        tmp.close()
        tables_raw = camelot.read_pdf(tmp.name, pages='all', flavor='lattice')
        for t in tables_raw:
            df = t.df
            tables.append({"page": t.page, "df": df})
    except Exception as e:
        # fallback: skip table extraction
        pass

    # chunk text by paragraphs of ~1500 chars
    chunks = []
    for block in text.split("\n\n"):
        if block.strip():
            if len(block) > 1500:
                for i in range(0, len(block), 1500):
                    chunks.append(block[i:i+1500])
            else:
                chunks.append(block)
    return chunks, tables
