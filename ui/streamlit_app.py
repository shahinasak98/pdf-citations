import streamlit as st
import requests

API_BASE = st.sidebar.text_input("API Base URL", "http://localhost:8000")

st.title("📄 PDF Chatbot with Citations")

st.header("1) Upload & Index PDF")
uploaded = st.file_uploader("Upload a PDF", type=["pdf"])

doc_id = st.session_state.get("document_id")

if st.button("Index PDF", disabled=uploaded is None):
    with st.spinner("Indexing..."):
        r = requests.post(f"{API_BASE}/index", files={"file": uploaded.getvalue()})
        if r.status_code != 200:
            st.error(r.text)
        else:
            data = r.json()
            st.session_state["document_id"] = data["document_id"]
            st.success(f"Indexed: {data['filename']} | document_id={data['document_id']} | chunks={data['chunks_indexed']}")

st.divider()

st.header("2) Ask Questions")
use_specific = st.checkbox("Use only the last indexed document", value=True)

question = st.text_input("Your question")
if st.button("Ask", disabled=not question.strip()):
    payload = {"question": question.strip()}
    if use_specific and st.session_state.get("document_id"):
        payload["document_id"] = st.session_state["document_id"]

    with st.spinner("Thinking..."):
        r = requests.post(f"{API_BASE}/ask", json=payload)
        if r.status_code != 200:
            st.error(r.text)
        else:
            data = r.json()
            st.subheader("Answer")
            st.write(data["answer"])

            st.subheader("Citations")
            for c in data["citations"]:
                st.markdown(f"**{c['filename']} — page {c['page']}**  \n`{c['chunk_id']}`")
                st.caption(c["snippet"])
                st.write("---")