
import streamlit as st
import pandas as pd

from src.services.pricing_service import (
    load_product_prices,
    update_selling_price
)


st.set_page_config(
    page_title="Product Pricing | OrderSathi",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Product Selling Price")
st.caption("Manage retail selling prices for your products.")


# Load current product prices
products = load_product_prices()

st.subheader("Current Product Prices")

display_df = products.copy()
display_df["price"] = display_df["price"].apply(
    lambda price: f"₹{float(price):,.2f}"
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


st.divider()

st.subheader("Update Selling Price")

product_names = products["product_name"].tolist()

selected_product = st.selectbox(
    "Select Product",
    product_names
)

current_price = float(
    products.loc[
        products["product_name"] == selected_product,
        "price"
    ].iloc[0]
)

st.info(
    f"Current selling price of {selected_product}: "
    f"₹{current_price:,.2f}"
)

new_price = st.number_input(
    "New Selling Price (₹)",
    min_value=0.01,
    value=max(current_price, 0.01),
    step=1.0,
    key=f"price_input_{selected_product}"
)


if st.button("Update Selling Price", type="primary"):

    result = update_selling_price(
        selected_product,
        new_price
    )

    if result["success"]:
        st.success(
            f"{selected_product} selling price updated "
            f"to ₹{new_price:,.2f}"
        )
        st.rerun()

    else:
        st.error(result["message"])

