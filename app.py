
import streamlit as st

st.set_page_config(
    page_title="ThreadTrace AI",
    page_icon="🧵",
    layout="wide"
)

st.sidebar.title("🧵 ThreadTrace AI")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Documents",
        "Orders",
        "Reports"
    ]
)

if page == "Dashboard":
    from ui import dashboard

elif page == "Documents":
    from ui import documents

elif page == "Orders":
    from ui import orders

elif page == "Reports":
    from ui import reports
  
