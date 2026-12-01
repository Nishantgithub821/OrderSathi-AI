
import streamlit as st
import pandas as pd

from src.services.low_stock_service import (
    get_low_stock_products,
    get_reorder_suggestions,
    update_reorder_level
)
from src.services.supplier_service import compare_suppliers
from src.database.inventory_db import get_inventory


st.set_page_config(
    page_title="Low Stock Alerts",
    page_icon="⚠️",
    layout="wide"
)

st.title("⚠️ Low Stock & Reorder Management")
st.caption("Monitor inventory and compare suppliers before purchasing.")

try:
    low_stock = get_low_stock_products()
    suggestions = get_reorder_suggestions()
    inventory = get_inventory()
except Exception as error:
    st.error(f"Unable to load inventory: {error}")
    st.stop()


critical = sum(x["priority"] == "Critical" for x in suggestions)
high = sum(x["priority"] == "High" for x in suggestions)
normal = sum(x["priority"] == "Normal" for x in suggestions)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Low Stock", len(low_stock))
col2.metric("Critical", critical)
col3.metric("High", high)
col4.metric("Normal", normal)

st.divider()

st.subheader("📦 Reorder Suggestions")

if suggestions:
    display_data = [
        {
            "Product": item["product_name"],
            "Current Stock": item["current_stock"],
            "Reorder Level": item["reorder_level"],
            "Shortage": item["shortage"],
            "Target Stock": item["target_stock"],
            "Suggested Order": item["suggested_quantity"],
            "Priority": item["priority"]
        }
        for item in suggestions
    ]

    st.dataframe(
        pd.DataFrame(display_data),
        use_container_width=True,
        hide_index=True
    )
else:
    st.success("All products have sufficient stock.")

st.divider()

st.subheader("🏪 Supplier Comparison")

if suggestions:
    for item in suggestions:
        product_name = item["product_name"]
        quantity = item["suggested_quantity"]

        with st.expander(f"{product_name} — Order {quantity} units"):

            if quantity <= 0:
                st.info("No reorder quantity is required.")
                continue

            try:
                result = compare_suppliers(product_name, quantity)

                if result.get("success"):
                    supplier_options = result["suppliers"]

                    supplier_df = pd.DataFrame(supplier_options)

                    st.dataframe(
                        supplier_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    best_supplier = supplier_options[0]

                    st.success(
                        f"Lowest cost: {best_supplier['supplier_name']} | "
                        f"Total: ₹{best_supplier['total_cost']:,.2f}"
                    )
                else:
                    st.warning(result.get("message", "No supplier available."))

            except Exception as error:
                st.error(f"Supplier comparison failed: {error}")

st.divider()

st.subheader("⚙️ Manage Reorder Levels")

if inventory:
    product_names = [item["product_name"] for item in inventory]

    selected_product = st.selectbox(
        "Select Product",
        product_names
    )

    selected_item = next(
        item for item in inventory
        if item["product_name"] == selected_product
    )

    current_level = int(selected_item["reorder_level"])

    new_level = st.number_input(
        "New Reorder Level",
        min_value=0,
        value=current_level,
        step=1
    )

    if st.button("Update Reorder Level"):
        try:
            update_reorder_level(selected_product, new_level)
            st.success("Reorder level updated successfully.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
else:
    st.info("No inventory products found.")

if st.button("🔄 Refresh Stock Alerts"):
    st.rerun()
