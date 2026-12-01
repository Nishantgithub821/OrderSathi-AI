from io import BytesIO

from src.database.purchase_db import (
    initialize_purchase_table,
    get_purchase_history,
    get_all_purchase_history,
)

from src.database.stock_movement_db import (
    get_stock_movement_history,
)
import streamlit as st
import pandas as pd

from src.services.shop_setup_ui import show_shop_category_setup
from src.database.shop_db import initialize_shop_categories
from src.database.shop_inventory_db import (
    initialize_shop_inventory,
    get_shop_inventory,
)

from src.services.order_service import create_order

from src.database.db import (
    initialize_database,
    save_order,
    get_order_history,
    update_order_status,
)

from src.database.purchase_db import (
    initialize_purchase_table,
    get_purchase_history,
)


# ---------------- APP CONFIG ----------------

st.set_page_config(
    page_title="OrderSathi AI",
    page_icon="📦",
    layout="wide",
)


# ---------------- PREMIUM UI DESIGN ----------------

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(circle at 10% 10%, #25205a 0%, transparent 30%),
        radial-gradient(circle at 90% 80%, #123b56 0%, transparent 35%),
        linear-gradient(135deg, #080d1c, #111827, #10152b);
    color: #f8fafc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #171b35);
    border-right: 1px solid rgba(255,255,255,0.08);
}

h1, h2, h3 {
    color: #f8fafc !important;
    letter-spacing: -0.5px;
}

.main-title {
    font-size: 3.2rem;
    font-weight: 900;
    background: linear-gradient(
        90deg,
        #60a5fa,
        #c084fc,
        #f472b6,
        #60a5fa
    );
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientMove 6s ease infinite;
}

@keyframes gradientMove {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.hero-box {
    padding: 30px;
    border-radius: 25px;
    background: linear-gradient(
        135deg,
        rgba(59,130,246,0.18),
        rgba(168,85,247,0.15),
        rgba(236,72,153,0.10)
    );
    border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 15px 50px rgba(0,0,0,0.25);
    margin-bottom: 25px;
    animation: fadeUp 0.8s ease;
}

.floating-box {
    display: inline-block;
    font-size: 65px;
    animation: floatBox 3s ease-in-out infinite;
    filter: drop-shadow(0 15px 20px rgba(96,165,250,0.35));
}

@keyframes floatBox {
    0%, 100% { transform: translateY(0) rotate(-5deg); }
    50% { transform: translateY(-14px) rotate(5deg); }
}

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    background: rgba(255,255,255,0.035);
    padding: 10px;
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,0.08);
}

.stTabs [data-baseweb="tab"] {
    background: rgba(255,255,255,0.04);
    border-radius: 12px;
    padding: 12px 20px;
    color: #cbd5e1;
    transition: all 0.25s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    background: rgba(139,92,246,0.2);
    transform: translateY(-2px);
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #6366f1, #a855f7) !important;
    color: white !important;
}

div[data-testid="stForm"],
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.045);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 20px;
    padding: 20px;
    box-shadow: 0 10px 35px rgba(0,0,0,0.18);
    transition: transform 0.25s ease, border 0.25s ease;
}

div[data-testid="stForm"]:hover {
    border-color: rgba(129,140,248,0.45);
}

input, textarea,
div[data-baseweb="select"] > div {
    background-color: rgba(255,255,255,0.06) !important;
    border-radius: 12px !important;
    border-color: rgba(255,255,255,0.12) !important;
    color: white !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #6366f1, #a855f7, #ec4899);
    color: white;
    border: none;
    border-radius: 13px;
    padding: 12px 22px;
    font-weight: 700;
    box-shadow: 0 7px 22px rgba(139,92,246,0.25);
    transition: all 0.25s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 12px 30px rgba(168,85,247,0.4);
    border: none;
    color: white;
}

div[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        rgba(59,130,246,0.13),
        rgba(168,85,247,0.13)
    );
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.18);
}

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 15px;
    overflow: hidden;
}

div[data-testid="stAlert"] {
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.12);
}

@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(15px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE INITIALIZATION ----------------

initialize_database()
initialize_purchase_table()
initialize_shop_categories()
initialize_shop_inventory()


# ---------------- SHOP SETUP ----------------

with st.expander("🏪 Type of Shop & Product Setup", expanded=True):
    show_shop_category_setup()


# ---------------- APP HEADER ----------------

st.title("📦 OrderSathi AI")
st.caption("Smart Purchase & Order Management for Retailers")


# ---------------- TABS ----------------

tab1, tab2, tab3 = st.tabs([
    "🛒 Create Order",
    "📋 Order History",
    "📦 Purchase History",
])


# ---------------- CREATE ORDER ----------------

with tab1:

    st.header("Create Customer Order")

    if "pending_order" not in st.session_state:
        st.session_state.pending_order = None

    if "last_saved_order_id" in st.session_state:
        st.success(
            f"Order #{st.session_state.last_saved_order_id} "
            "approved and saved successfully!"
        )
        del st.session_state.last_saved_order_id

    shop_products = get_shop_inventory()

    if not shop_products:

        st.warning(
            "No products available. Please add products "
            "in Type of Shop & Product Setup first."
        )

    else:

        st.subheader("Select Products")

        st.caption(
            "Select the products purchased by the customer "
            "and enter their quantities."
        )

        with st.form("customer_order_form"):

            customer = st.text_input("Customer Name")

            st.divider()

            order_rows = []

            for index, product in enumerate(shop_products):

                product_name = product["product_name"]
                product_id = product.get("product_id") or index
                available_stock = int(
                    float(product.get("stock") or 0)
                )

                col1, col2 = st.columns([3, 1])

                with col1:

                    selected = st.checkbox(
                        f"**{product_name}**",
                        key=f"order_select_{product_id}_{index}",
                    )

                    st.caption(
                        f"Available stock: {available_stock} "
                        f"{product.get('unit', 'piece')}"
                    )

                with col2:

                    quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        value=1,
                        step=1,
                        key=f"order_quantity_{product_id}_{index}",
                    )

                if selected:
                    order_rows.append({
                        "product_name": product_name,
                        "quantity": int(quantity),
                    })

            st.divider()

            submitted = st.form_submit_button(
                "Generate Bill Preview",
                type="primary",
                width="stretch",
            )

        if submitted:

            st.session_state.pending_order = None

            if not customer.strip():

                st.warning("Please enter customer name.")

            elif not order_rows:

                st.warning("Please select at least one product.")

            else:

                order = create_order(order_rows)

                if order["success"]:

                    st.session_state.pending_order = {
                        "order": order,
                        "customer": customer.strip(),
                    }

                else:

                    for error in order["errors"]:
                        st.error(error)

    # ---------------- BILL PREVIEW ----------------

    pending = st.session_state.pending_order

    if pending:

        order = pending["order"]

        st.divider()
        st.subheader("🧾 Customer Bill Preview")

        st.write("Customer:", pending["customer"])

        bill_items = pd.DataFrame(order["items"])

        st.dataframe(
            bill_items,
            width="stretch",
            hide_index=True,
        )

        st.metric(
            "Grand Total",
            f"₹{order['total_amount']:,.2f}",
        )

        st.warning(
            "This order is not saved yet. "
            "Approve it to confirm the order and deduct stock."
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Approve & Save Order",
                type="primary",
                width="stretch",
            ):

                try:

                    order_id = save_order(
                        order,
                        pending["customer"],
                    )

                    update_order_status(order_id, "Approved")

                    st.session_state.last_saved_order_id = order_id
                    st.session_state.pending_order = None

                    st.rerun()

                except Exception as error:

                    st.error(f"Could not save order: {error}")

        with col2:

            if st.button(
                "Reject Order",
                width="stretch",
            ):

                st.session_state.pending_order = None

                st.success(
                    "Order rejected. No stock was deducted."
                )

                st.rerun()


# ---------------- ORDER HISTORY ----------------

with tab2:

    st.header("Customer Order History")

    orders = get_order_history()

    if orders:

        history_data = []

        for order in orders:

            history_data.append({
                "Order ID": order["order_id"],
                "Customer": order["customer"],
                "Total Amount": order["total"],
                "Status": order["status"],
                "Date": order["created_at"],
            })

        st.dataframe(
            pd.DataFrame(history_data),
            width="stretch",
            hide_index=True,
        )

        selected_id = st.selectbox(
            "View Order Details",
            [o["order_id"] for o in orders],
        )

        selected_order = next(
            o for o in orders
            if o["order_id"] == selected_id
        )

        st.subheader(f"Order #{selected_id}")

        st.write("Customer:", selected_order["customer"])

        st.dataframe(
            pd.DataFrame(selected_order["items"]),
            width="stretch",
            hide_index=True,
        )

        st.metric(
            "Order Total",
            f"₹{selected_order['total']:,.2f}",
        )

    else:

        st.info("No customer orders available yet.")


# ---------------- PURCHASE HISTORY ----------------


# ---------------- PURCHASE HISTORY ----------------

with tab3:

    st.header("Supplier Purchase History")

    show_previous = st.checkbox(
        "Show Previous Records",
        value=False,
        help="Archived purchase records bhi show karega."
    )

    if show_previous:
        purchases = get_all_purchase_history()
    else:
        purchases = get_purchase_history()

    if purchases:

        purchase_df = pd.DataFrame(purchases)

        purchase_df = purchase_df.rename(columns={
            "purchase_id": "Purchase ID",
            "supplier_name": "Supplier",
            "product_name": "Product",
            "quantity": "Quantity",
            "price_per_bag": "Price Per Bag",
            "total_amount": "Total Amount",
            "purchase_date": "Purchase Date",
            "is_archived": "Archived",
        })

        st.dataframe(
            purchase_df,
            width="stretch",
            hide_index=True,
        )

        total_purchase = sum(
            float(p.get("total_amount") or 0)
            for p in purchases
        )

        st.metric(
            "Total Recorded Purchases",
            f"₹{total_purchase:,.2f}",
        )

    else:
        st.info("No purchase records available yet.")

    st.divider()
    st.subheader("📊 Export Complete History")

    if st.button("Prepare Excel Report"):

        try:
            all_purchases = get_all_purchase_history()

            movements = get_stock_movement_history(
                limit=100000
            )

            purchase_export = pd.DataFrame(all_purchases)
            movement_export = pd.DataFrame(movements)

            output = BytesIO()

            with pd.ExcelWriter(
                output,
                engine="openpyxl"
            ) as writer:

                purchase_export.to_excel(
                    writer,
                    sheet_name="Purchase History",
                    index=False
                )

                movement_export.to_excel(
                    writer,
                    sheet_name="Stock Movement History",
                    index=False
                )

            output.seek(0)

            st.download_button(
                label="Download Excel File",
                data=output.getvalue(),
                file_name="OrderSathi_History.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

            st.success("Excel report is ready!")

        except Exception as e:
            st.error(f"Excel export failed: {e}")

