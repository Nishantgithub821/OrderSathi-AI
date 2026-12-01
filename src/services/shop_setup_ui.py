
import streamlit as st
import pandas as pd

from src.services.catalog_service import (
    load_categories,
    get_products_by_category,
)

from src.database.shop_db import (
    get_shop_categories,
    save_shop_categories,
)

from src.database.shop_inventory_db import (
    get_shop_inventory,
    add_product_to_shop,
    create_custom_product,
)


def show_shop_category_setup():

    st.header("🏪 Type of Shop")
    st.caption("Select all categories that match your shop.")

    categories = load_categories()

    category_names = {
        category["category_name"]: category["category_id"]
        for category in categories
    }

    saved_categories = get_shop_categories()

    saved_ids = {
        category["category_id"]
        for category in saved_categories
    }

    default_names = [
        name
        for name, category_id in category_names.items()
        if category_id in saved_ids
    ]

    selected_names = st.multiselect(
        "Select Type of Shop",
        options=list(category_names.keys()),
        default=default_names,
        key="shop_category_selector",
    )

    if st.button("Save Shop Categories", type="primary"):

        if not selected_names:
            st.warning("Please select at least one shop category.")

        else:
            selected_ids = [
                category_names[name]
                for name in selected_names
            ]

            save_shop_categories(selected_ids)
            st.success("Shop categories saved!")
            st.rerun()

    saved_categories = get_shop_categories()

    selected_category_ids = [
        category["category_id"]
        for category in saved_categories
    ]

    if not selected_category_ids:
        st.info("Select and save your shop categories first.")
        return

    st.divider()
    st.subheader("🛍️ Add Products to Your Shop")

    selected_category_names = {
        category["category_name"]: category["category_id"]
        for category in saved_categories
    }

    selected_category_name = st.selectbox(
        "Choose a category",
        options=list(selected_category_names.keys()),
        key="product_category_selector",
    )

    category_id = selected_category_names[selected_category_name]

    catalog_products = get_products_by_category(category_id)

    existing_names = {
        product["product_name"].strip().lower()
        for product in get_shop_inventory()
    }

    available_catalog = [
        product
        for product in catalog_products
        if product["product_name"].strip().lower()
        not in existing_names
    ]

    if available_catalog:

        product_options = {
            product["product_name"]: product
            for product in available_catalog
        }

        selected_products = st.multiselect(
            "Choose products from starter catalog",
            options=list(product_options.keys()),
            key=f"catalog_products_{category_id}",
        )

        if selected_products:

            st.caption(
                "Set the opening stock quantity for every selected product."
            )

            quantity_data = []

            for name in selected_products:
                product = product_options[name]

                quantity_data.append({
                    "Product": name,
                    "Quantity": float(
                        product.get("opening_stock") or 0
                    ),
                    "Selling Price": float(
                        product.get("selling_price") or 0
                    ),
                })

            edited_products = st.data_editor(
                pd.DataFrame(quantity_data),
                use_container_width=True,
                hide_index=True,
                key=f"catalog_quantity_editor_{category_id}",
                column_config={
                    "Product": st.column_config.TextColumn(
                        "Product",
                        disabled=True,
                    ),
                    "Quantity": st.column_config.NumberColumn(
                        "Opening Stock",
                        min_value=0,
                        step=1,
                        required=True,
                    ),
                    "Selling Price": st.column_config.NumberColumn(
                        "Selling Price (₹)",
                        min_value=0.0,
                        step=1.0,
                        required=True,
                    ),
                },
            )

            if st.button(
                "Add Selected Products to Shop",
                type="primary",
            ):

                added = 0

                for _, row in edited_products.iterrows():

                    name = str(row["Product"]).strip()

                    try:
                        quantity = float(row["Quantity"])
                        price = float(row["Selling Price"])

                        if quantity < 0 or price < 0:
                            st.error(
                                f"Invalid quantity or price for {name}"
                            )
                            continue

                        product = product_options[name]

                        add_product_to_shop({
                            "product_id": product.get("product_id"),
                            "category_id": category_id,
                            "product_name": name,
                            "aliases": product.get("aliases", ""),
                            "unit": product.get("unit", "piece"),
                            "selling_price": price,
                            "stock": quantity,
                        })

                        added += 1

                    except (ValueError, TypeError) as error:
                        st.error(f"{name}: {error}")

                if added:
                    st.success(
                        f"{added} products added with their opening stock!"
                    )
                    st.rerun()

    else:
        st.info("No new starter products available in this category.")

    st.divider()
    st.subheader("➕ Add Your Own Product")

    with st.form("add_custom_shop_product", clear_on_submit=True):

        custom_name = st.text_input("Product Name")

        custom_aliases = st.text_input(
            "Product Aliases",
            placeholder="Example: namak | salt",
        )

        custom_unit = st.selectbox(
            "Unit",
            [
                "piece",
                "packet",
                "kg",
                "gram",
                "litre",
                "box",
                "bag",
                "dozen",
            ],
        )

        col1, col2 = st.columns(2)

        with col1:
            custom_price = st.number_input(
                "Selling Price (₹)",
                min_value=0.0,
                step=1.0,
            )

        with col2:
            custom_stock = st.number_input(
                "Opening Stock",
                min_value=0.0,
                step=1.0,
            )

        submitted = st.form_submit_button(
            "Add Custom Product",
            type="primary",
        )

        if submitted:

            if not custom_name.strip():
                st.warning("Please enter a product name.")

            else:
                try:
                    create_custom_product(
                        category_id=category_id,
                        product_name=custom_name.strip(),
                        unit=custom_unit,
                        selling_price=custom_price,
                        stock=custom_stock,
                    )

                    add_product_to_shop({
                        "product_name": custom_name.strip(),
                        "category_id": category_id,
                        "aliases": custom_aliases.strip(),
                        "unit": custom_unit,
                        "selling_price": custom_price,
                    })

                    st.success(
                        f"{custom_name.strip()} added successfully!"
                    )

                    st.rerun()

                except Exception as error:
                    st.error(f"Could not add product: {error}")

    st.divider()
    st.subheader("📦 Products Already Added")

    shop_products = get_shop_inventory()

    visible_products = [
        product
        for product in shop_products
        if product.get("category_id") in selected_category_ids
    ]

    if visible_products:

        st.dataframe(
            [
                {
                    "Product": product["product_name"],
                    "Category": product["category_id"],
                    "Unit": product.get("unit", "piece"),
                    "Selling Price (₹)": product.get("selling_price", 0),
                    "Available Stock": product.get("stock", 0),
                }
                for product in visible_products
            ],
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info("No products added yet.")
