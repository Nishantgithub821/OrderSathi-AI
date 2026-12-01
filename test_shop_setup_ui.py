
import streamlit as st

from src.services.shop_setup_ui import show_shop_category_setup
from src.services.catalog_service import (
    load_categories,
    get_products_by_category,
)
from src.database.shop_db import (
    initialize_shop_categories,
    get_shop_categories,
)
from src.database.shop_inventory_db import (
    initialize_shop_inventory,
    add_product_to_shop,
    create_custom_product,
    get_shop_inventory,
)


st.set_page_config(
    page_title="OrderSathi Shop Setup",
    page_icon="🛍️",
    layout="wide",
)

# Initialize database tables
initialize_shop_categories()
initialize_shop_inventory()

if "setup_step" not in st.session_state:
    st.session_state["setup_step"] = "categories"

st.title("OrderSathi AI")

# ----------------------------------
# STEP 1: SELECT SHOP CATEGORIES
# ----------------------------------

if st.session_state["setup_step"] == "categories":

    show_shop_category_setup()

# ----------------------------------
# STEP 2: PRODUCT SETUP
# ----------------------------------

else:

    selected_categories = get_shop_categories()

    if not selected_categories:
        st.warning("Please select your shop categories first.")

        if st.button("Choose Categories"):
            st.session_state["setup_step"] = "categories"
            st.rerun()

    else:

        st.header("Set Up Your Shop Products")
        st.caption(
            "Set selling price and opening stock, "
            "then add products to your shop."
        )

        inventory = get_shop_inventory()

        inventory_by_id = {
            item["product_id"]: item
            for item in inventory
        }

        for category in selected_categories:

            category_id = category["category_id"]
            category_name = category["category_name"]

            with st.expander(
                f"{category_name}",
                expanded=True,
            ):

                products = get_products_by_category(
                    category_id
                )

                if products:

                    st.write(
                        f"Catalog products: {len(products)}"
                    )

                    for product in products:

                        product_id = product["product_id"]
                        product_name = product["product_name"]

                        existing = inventory_by_id.get(
                            product_id
                        )

                        if existing:
                            default_price = float(
                                existing["selling_price"] or 0
                            )
                            default_stock = float(
                                existing["stock"] or 0
                            )
                        else:
                            default_price = float(
                                product.get("selling_price") or 0
                            )
                            default_stock = float(
                                product.get("opening_stock") or 0
                            )

                        st.markdown(
                            f"**{product_name}**"
                        )

                        with st.form(
                            key=f"product_form_{product_id}"
                        ):

                            col1, col2 = st.columns(2)

                            with col1:
                                price = st.number_input(
                                    "Selling Price (₹)",
                                    min_value=0.0,
                                    value=default_price,
                                    step=1.0,
                                    key=f"price_{product_id}",
                                )

                            with col2:
                                stock = st.number_input(
                                    "Opening Stock",
                                    min_value=0.0,
                                    value=default_stock,
                                    step=1.0,
                                    key=f"stock_{product_id}",
                                )

                            button_label = (
                                "Update Product"
                                if existing
                                else "Add to Shop"
                            )

                            submitted = st.form_submit_button(
                                button_label,
                                type="primary",
                            )

                            if submitted:

                                add_product_to_shop(
                                    product,
                                    selling_price=price,
                                    stock=stock,
                                )

                                st.success(
                                    f"{product_name} saved!"
                                )

                                st.rerun()

                else:

                    st.info(
                        "No starter products in this category. "
                        "You can add your own products below."
                    )

                # ----------------------------------
                # ADD CUSTOM PRODUCT
                # ----------------------------------

                st.markdown("### Add New Product")

                with st.form(
                    key=f"custom_product_form_{category_id}"
                ):

                    new_name = st.text_input(
                        "Product Name",
                        key=f"name_{category_id}",
                    )

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        new_unit = st.selectbox(
                            "Unit",
                            [
                                "piece",
                                "packet",
                                "box",
                                "kg",
                                "gram",
                                "litre",
                                "ml",
                                "dozen",
                                "pair",
                                "bag",
                                "bottle",
                                "pack",
                                "roll",
                            ],
                            key=f"unit_{category_id}",
                        )

                    with col2:
                        new_price = st.number_input(
                            "Selling Price (₹)",
                            min_value=0.0,
                            value=0.0,
                            step=1.0,
                            key=f"new_price_{category_id}",
                        )

                    with col3:
                        new_stock = st.number_input(
                            "Opening Stock",
                            min_value=0.0,
                            value=0.0,
                            step=1.0,
                            key=f"new_stock_{category_id}",
                        )

                    add_custom = st.form_submit_button(
                        "Add New Product",
                        type="primary",
                    )

                    if add_custom:

                        if not new_name.strip():
                            st.warning(
                                "Please enter a product name."
                            )

                        else:

                            create_custom_product(
                                category_id=category_id,
                                product_name=new_name,
                                unit=new_unit,
                                selling_price=new_price,
                                stock=new_stock,
                            )

                            st.success(
                                f"{new_name} added to your shop!"
                            )

                            st.rerun()

        # ----------------------------------
        # SHOP INVENTORY
        # ----------------------------------

        st.divider()
        st.header("Your Shop Inventory")

        inventory = get_shop_inventory()

        if inventory:

            category_name_map = {
                category["category_id"]:
                category["category_name"]
                for category in load_categories()
            }

            for item in inventory:

                item_category = category_name_map.get(
                    item["category_id"],
                    "Unknown Category",
                )

                st.write(
                    f"**{item['product_name']}** "
                    f"| {item_category} "
                    f"| ₹{item['selling_price']} "
                    f"| Stock: {item['stock']}"
                )

        else:

            st.info(
                "No products added yet. "
                "Add products from the categories above."
            )

        st.divider()

        if st.button("Back to Categories"):
            st.session_state["setup_step"] = "categories"
            st.rerun()
