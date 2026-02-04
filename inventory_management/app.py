import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date
from billing import generate_bill_text

# ---------- DB Connection ----------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="123456",  # change if needed
    database="inventory_db"
)
cursor = conn.cursor()

st.set_page_config(page_title="Inventory & Billing", layout="wide")
st.title("🛒 Inventory & Billing Management App")

# ---------- Session State ----------
if "cart" not in st.session_state:
    st.session_state.cart = []

# ---------- Sidebar ----------
menu = st.sidebar.selectbox(
    "Menu",
    ["Add Product", "Billing", "Daily Sales"]
)

# ---------- Add Product ----------
if menu == "Add Product":
    st.subheader("➕ Add Product")

    name = st.text_input("Product Name")
    price = st.number_input("Price", min_value=0.0)
    stock = st.number_input("Stock", min_value=0, step=1)

    if st.button("Add Product"):
        cursor.execute(
            "INSERT INTO products (name, price, stock) VALUES (%s,%s,%s)",
            (name, price, stock)
        )
        conn.commit()
        st.success("Product added successfully")

# ---------- Billing ----------
elif menu == "Billing":
    st.subheader("🧾 Billing Section")

    cursor.execute("SELECT id, name, price, stock FROM products")
    products = cursor.fetchall()

    col1, col2 = st.columns(2)

    with col1:
        product = st.selectbox(
            "Select Product",
            products,
            format_func=lambda x: f"{x[1]} (₹{x[2]})"
        )
        qty = st.number_input("Quantity", min_value=1, max_value=product[3])

        if st.button("Add to Cart"):
            subtotal = qty * float(product[2])
            st.session_state.cart.append({
                "id": product[0],
                "name": product[1],
                "qty": qty,
                "subtotal": subtotal
            })
            st.success("Added to cart")

    with col2:
        st.write("### 🛍️ Cart")
        total = sum(item["subtotal"] for item in st.session_state.cart)
        for item in st.session_state.cart:
            st.write(f"{item['name']} x {item['qty']} = ₹{item['subtotal']}")

        st.metric("Total Amount", f"₹ {total}")

        if st.button("Generate Bill"):
            cursor.execute(
                "INSERT INTO bills (bill_date, total_amount) VALUES (%s,%s)",
                (date.today(), total)
            )
            bill_id = cursor.lastrowid

            for item in st.session_state.cart:
                cursor.execute(
                    "INSERT INTO bill_items (bill_id, product_id, quantity) VALUES (%s,%s,%s)",
                    (bill_id, item["id"], item["qty"])
                )
                cursor.execute(
                    "UPDATE products SET stock = stock - %s WHERE id = %s",
                    (item["qty"], item["id"])
                )

            conn.commit()
            bill_text = generate_bill_text(st.session_state.cart, total)

            st.download_button(
                "Download Bill",
                bill_text,
                file_name="bill.txt"
            )

            st.success("Bill generated successfully")
            st.session_state.cart.clear()

# ---------- Daily Sales ----------
elif menu == "Daily Sales":
    st.subheader("📊 Daily Sales Summary")

    query = """
    SELECT bill_date, SUM(total_amount) AS total_sales
    FROM bills
    GROUP BY bill_date
    """
    df = pd.read_sql(query, conn)

    if not df.empty:
        st.metric("Today's Sales", f"₹ {df.iloc[-1]['total_sales']}")
        st.dataframe(df)
    else:
        st.info("No sales yet")
