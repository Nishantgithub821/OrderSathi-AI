import streamlit as st
import pandas as pd

from src.services.product_service import load_products
from src.services.order_service import create_order
from src.database.db import initialize_database, save_order, get_order_history

st.set_page_config(page_title="OrderSathi AI", page_icon="📦", layout="wide")

initialize_database()

st.title("📦 OrderSathi AI")
st.caption("Smart Order Management for Wholesalers")

tab1, tab2 = st.tabs(["Create Order", "Order History"])

# CREATE ORDER
with tab1:
    st.subheader("Create New Order")

    products = load_products()

    with st.form("order_form"):
        customer = st.text_input("Customer Name")

        product_name = st.selectbox("Select Product", products["product_name"].tolist())

        quantity = st.number_input("Quantity", min_value=1, value=1, step=1)

        submitted = st.form_submit_button("Generate Order")

    if submitted:
        if not customer.strip():
            st.warning("Please enter customer name.")
        else:
            order = create_order([{"product_name": product_name, "quantity": quantity}])

            if order["success"]:
                order_id = save_order(order, customer)

                st.success(f"Order #{order_id} saved successfully!")

                st.metric("Total Amount", f"₹{order['total_amount']:.2f}")

                st.write("Order Details")
                st.dataframe(pd.DataFrame(order["items"]), use_container_width=True)
            else:
                for error in order["errors"]:
                    st.error(error)

# ORDER HISTORY
with tab2:
    st.subheader("Previous Orders")

    orders = get_order_history()

    if orders:
        history_data = []

        for order in orders:
            history_data.append(
                {
                    "Order ID": order["order_id"],
                    "Customer": order["customer"],
                    "Total": order["total"],
                    "Status": order["status"],
                    "Date": order["created_at"],
                }
            )

        st.dataframe(
            pd.DataFrame(history_data), use_container_width=True, hide_index=True
        )
    else:
        st.info("No orders available yet.")


# SUPPLIER COMPARISON
st.divider()
st.header("🏭 Supplier Price Comparison")

from src.services.supplier_service import compare_suppliers

product_options = ["Cattle Feed", "Khal"]

selected_product = st.selectbox("Select Product to Purchase", product_options)

purchase_quantity = st.number_input("Required Bags", min_value=1, value=20)

if st.button("Compare Supplier Prices"):
    result = compare_suppliers(selected_product, purchase_quantity)

    if result["success"]:
        supplier_data = result["suppliers"]

        st.subheader("Available Supplier Rates")

        st.dataframe(
            pd.DataFrame(supplier_data), use_container_width=True, hide_index=True
        )

        best = supplier_data[0]

        st.success(f"Best eligible supplier: {best['supplier_name']}")

        st.metric("Purchase Cost", f"₹{best['total_cost']:,.2f}")

    else:
        st.warning(result["message"])
