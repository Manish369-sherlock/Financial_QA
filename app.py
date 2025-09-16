import streamlit as st
from pdf_parser import extract_from_pdf
from excel_parser import extract_from_excel
from processor import extract_key_metrics, pretty_print_tables
from rag import Retriever, generate_answer
import os

st.set_page_config(page_title="Financial Document Q&A", layout="wide")

st.title("📊 Financial Document Q&A Assistant")
st.markdown("Upload financial statements (PDF / Excel). Ask questions about revenue, profit, expenses, etc.")

# Initialize retriever (keeps index in session state)
if "retriever" not in st.session_state:
    st.session_state.retriever = Retriever()  # empty at start
    st.session_state.docs_added = False
    st.session_state.all_extracted_tables = []

with st.sidebar:
    st.header("Upload Documents")
    uploaded_files = st.file_uploader("Upload PDF or Excel files", accept_multiple_files=True, type=['pdf','xls','xlsx'], key="uploader")
    ollama_url = st.text_input("Ollama API URL (optional)", value="http://localhost:11434", help="Set to your Ollama endpoint; leave default if using local Ollama.")
    st.markdown("---")
    st.write("Status")
    st.write("Documents indexed:" , st.session_state.get("docs_added", False))

# Process uploads
if uploaded_files:
    all_extracted = []
    st.info("Processing uploaded files...")
    for f in uploaded_files:
        fname = f.name.lower()
        st.write(f"Processing: {f.name}")
        if fname.endswith(".pdf"):
            text_chunks, tables = extract_from_pdf(f)
        else:
            text_chunks, tables = extract_from_excel(f)
        # add to retriever
        st.session_state.retriever.add_documents(text_chunks, meta={"source": f.name})
        all_extracted.extend(tables)
    st.session_state.docs_added = True
    st.session_state.all_extracted_tables = all_extracted
    st.success("Documents processed and indexed.")

# show extracted tables / metrics
st.header("Extracted Data & Key Metrics")
if st.session_state.docs_added:
    # display summary (from indexed docs)
    doc_list = st.session_state.retriever.list_documents(limit=10)
    st.subheader("Indexed document chunks (preview)")
    for d in doc_list:
        st.write(f"**Source:** {d.get('meta',{}).get('source','unknown')}")
        st.write(d.get('text')[:500])
    # extract key metrics across indexed data
    metrics = extract_key_metrics(st.session_state.retriever.get_all_text())
    st.subheader("Detected key financial metrics (heuristic)")
    st.table(metrics)

    st.subheader("Tables extracted (preview)")
    pretty_print_tables(st.session_state.all_extracted_tables, st=st)
else:
    st.info("No documents processed yet. Upload PDF or Excel files on the left.")

# Chat interface
st.header("Ask questions")
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

question = st.text_input("Ask a question about the uploaded documents", key="question_input")
if st.button("Ask") and question:
    if not st.session_state.docs_added:
        st.warning("Please upload and process at least one financial document first.")
    else:
        with st.spinner("Retrieving and generating answer..."):
            retrieved = st.session_state.retriever.retrieve(question, top_k=5)
            answer = generate_answer(question, retrieved, ollama_url=ollama_url)
        st.session_state.chat_history.append({"q": question, "a": answer})
        st.success("Answer generated")

# show conversation
if st.session_state.chat_history:
    st.subheader("Conversation")
    for turn in reversed(st.session_state.chat_history):
        st.markdown(f"**Q:** {turn['q']}")
        st.markdown(f"**A:** {turn['a']}")
