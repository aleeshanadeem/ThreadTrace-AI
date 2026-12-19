
import streamlit as st

st.title("📄 Document Management")
st.subheader("ThreadTrace AI")

st.write("Upload and manage your project documents.")

uploaded_file = st.file_uploader(
    "Upload a document",
    type=["pdf", "docx", "txt", "csv"]
)

if uploaded_file:
    st.success(f"{uploaded_file.name} uploaded successfully!")

st.divider()

st.header("Document Overview")

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Documents", "0")

with col2:
    st.metric("Processed Documents", "0")

st.info("Your uploaded documents will appear here.")

st.header("Document Traceability")
st.write("Track document status and processing history.")
