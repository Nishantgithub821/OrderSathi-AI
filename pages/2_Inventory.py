
import streamlit as st
import pandas as pd

from src.database.inventory_db import (
    initialize_inventory,
    get_inventory,
    add_stock,
    reduce_stock
)

st.set_page_config(
    page_title="OrderSathi Inventory",
    page_icon="📦",
    layout="wide"
)

initialize_inventory()

st.title("📦 Inventory Management")
st.caption("Track stock, manage quantities and identify low-stock products.")

inventory = get_inventory()

if not inventory:
    st.warning("No inventory records found.")
    st.stop()

df = pd.DataFrame(inventory)

# Inventory overview
total_products = len(df)
total_stock = int(df["stock"].sum())
low_stock = df[df["stock"] <= df["reorder_level"]]

col1, col2, col3 = st.columns(3)

col1.metric("Total Products", total_products)
col2.metric("Total Stock Units", total_stock)
col3.metric("Low Stock Products", len(low_stock))

st.divider()

# Current inventory
st.subheader("Current Stock")

st.dataframe(
    df[["product_name", "stock", "reorder_level", "updated_at"]],
    use_container_width=True,
    hide_index=True
)

# Low stock alert
st.subheader("⚠️ Low Stock Alerts")

if not low_stock.empty:
    st.warning("Some products have reached their reorder level.")

    st.dataframe(
        low_stock[["product_name", "stock", "reorder_level"]],
        use_container_width=True,
        hide_index=True
    )
else:
    st.success("All products have sufficient stock.")

st.divider()

# Stock management
st.subheader("Update Stock")

product_names = df["product_name"].tolist()

col1, col2 = st.columns(2)

with col1:
    st.markdown("### ➕ Add Stock")

    with st.form("add_stock_form"):
        add_product = st.selectbox(
            "Select Product",
            product_names,
            key="add_product"
        )

        add_quantity = st.number_input(
            "Quantity to Add",
            min_value=1,
            step=1,
            key="add_quantity"
        )

        add_submit = st.form_submit_button(
            "Add Stock",
            type="primary"
        )

    if add_submit:
        try:
            add_stock(add_product, int(add_quantity))
            st.success(f"Added {add_quantity} units to {add_product}.")
            st.rerun()
        except Exception as error:
            st.error(str(error))

with col2:
    st.markdown("### ➖ Reduce Stock")

    with st.form("reduce_stock_form"):
        reduce_product = st.selectbox(
            "Select Product",
            product_names,
            key="reduce_product"
        )

        reduce_quantity = st.number_input(
            "Quantity to Reduce",
            min_value=1,
            step=1,
            key="reduce_quantity"
        )

        reduce_submit = st.form_submit_button(
            "Reduce Stock"
        )

    if reduce_submit:
        try:
            reduce_stock(
                reduce_product,
                int(reduce_quantity)
            )
            st.success(
                f"Reduced {reduce_quantity} units from {reduce_product}."
            )
            st.rerun()
        except Exception as error:
            st.error(str(error))
