import streamlit as st
import mysql.connector
import re

# ---------------- DB Connection ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456",
        database="complaint_db"
    )

st.set_page_config(page_title="Complaint Registration")
st.title("📝 Online Complaint Registration")

st.subheader("Register Your Complaint")

# -------- Input Fields --------
name = st.text_input("Full Name")
email = st.text_input("Email")
category = st.selectbox(
    "Complaint Category",
    ["Network Issue", "Payment Issue", "Service Issue", "Other"]
)
description = st.text_area("Complaint Description")

# -------- Input Validation --------
def valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

if st.button("Submit Complaint"):
    if not name or not email or not description:
        st.error("⚠️ All fields are required")
    elif not valid_email(email):
        st.error("⚠️ Invalid email format")
    else:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO complaints (name, email, category, description)
            VALUES (%s, %s, %s, %s)
            """,
            (name, email, category, description)
        )
        conn.commit()
        complaint_id = cur.lastrowid
        conn.close()

        st.success(f"✅ Complaint submitted successfully!")
        st.info(f"📌 Your Complaint ID is: **{complaint_id}**")
