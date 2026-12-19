
import streamlit as st

st.title("📦 Order Management")
st.subheader("ThreadTrace AI")

st.write("Monitor and manage supplier orders.")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Orders", "0")

with col2:
    st.metric("Pending Orders", "0")

with col3:
    st.metric("Completed Orders", "0")

st.divider()

st.header("Order Information")

with st.form("order_form"):
    order_id = st.text_input("Order ID")
    supplier = st.text_input("Supplier Name")
    product = st.text_input("Product Name")
    status = st.selectbox(
        "Order Status",
        ["Pending", "Processing", "Completed"]
    )

    submitted = st.form_submit_button("Add Order")

    if submitted:
        if order_id and supplier and product:
            st.success("Order information submitted!")
        else:
            st.warning("Please fill all fields.")

st.divider()

st.info("Your order tracking information will appear here.")
