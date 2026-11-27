import streamlit as st
from pathlib import Path
from api_client import get_documents, upload_document, delete_document

st.set_page_config(page_title="Documents - AI Academic Assistant", page_icon="📚", layout="wide")

css_file = Path("css/style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text()}</style>", unsafe_allow_html=True)

st.markdown("""
<div class="hero-gradient-card" style="padding: 1.8rem 2rem;">
    <h1 style="font-size: 2.2rem;">📚 Document Vault & Management</h1>
    <p>Upload and organize PDF study materials. Files are saved to the backend storage and indexed for RAG retrieval.</p>
</div>
""", unsafe_allow_html=True)

# Fetch latest documents from backend
docs = get_documents()

col_upload, col_list = st.columns([2, 3], gap="large")

with col_upload:
    st.subheader("Upload PDF Document")
    with st.container(border=True):
        uploaded_file = st.file_uploader("Select PDF File", type=["pdf"])
        doc_desc = st.text_input("Document Description / Topic", placeholder="e.g. Chapter 1 Notes")

        if uploaded_file is not None:
            st.write(f"📁 **File:** `{uploaded_file.name}`")
            st.write(f"📊 **Size:** `{uploaded_file.size / 1024:.1f} KB`")

        if st.button("Upload to Backend", use_container_width=True):
            if uploaded_file is None:
                st.error("Please choose a PDF file first.")
            elif uploaded_file.size == 0:
                st.error("The selected file is empty.")
            else:
                with st.spinner("Uploading and processing with FastAPI backend..."):
                    res = upload_document(
                        file_name=uploaded_file.name,
                        file_bytes=uploaded_file.getvalue(),
                        description=doc_desc
                    )
                    if res:
                        st.success(f"Successfully uploaded: **{uploaded_file.name}** to backend database!")
                        st.rerun()
                    else:
                        st.error("Backend upload failed or returned an error.")

with col_list:
    st.subheader("Indexed Documents")
    st.caption(f"Total Documents in Vault: **{len(docs)}**")

    for doc in docs:
        with st.container(border=True):
            c1, c2, c3 = st.columns([3, 2, 1])
            with c1:
                st.markdown(f"📄 **{doc['filename']}**")
                st.caption(f"Size: {doc['file_size_kb']} KB • {doc.get('description', '')}")
            with c2:
                st.caption(f"Date: {str(doc.get('upload_date', ''))[:10]}")
                st.markdown('<span class="badge-emerald">Indexed</span>', unsafe_allow_html=True)
            with c3:
                if st.button("Delete", key=f"del_{doc['id']}"):
                    if delete_document(doc["id"]):
                        st.success("Deleted!")
                        st.rerun()
                    else:
                        st.error("Failed to delete.")
