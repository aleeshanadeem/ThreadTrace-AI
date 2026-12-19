
import streamlit as st

st.set_page_config(
    page_title="ThreadTrace AI",
    page_icon="🧵",
    layout="wide"
)

st.title("🧵 ThreadTrace AI")
st.subheader("Generative & Agentic AI Hackathon Project")

st.write("Welcome to your ThreadTrace AI dashboard.")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Documents", "0")

with col2:
    st.metric("Orders", "0")

with col3:
    st.metric("Reports", "0")

st.divider()

st.header("Dashboard Overview")

st.info("Your document traceability dashboard is ready.")

st.write("Use the navigation menu to explore documents, orders and reports.")
