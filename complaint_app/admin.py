import streamlit as st
import mysql.connector
import pandas as pd

# ---------------- DB Connection ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456",
        database="complaint_db"
    )

st.set_page_config(page_title="Admin Panel", layout="wide")
st.title("🛠 Admin Complaint Management")

menu = st.sidebar.selectbox(
    "Admin Menu",
    ["View All Complaints", "Search Complaint"]
)

# ---------------- View All Complaints ----------------
if menu == "View All Complaints":
    st.subheader("📋 All Complaints")

    conn = get_connection()
    df = pd.read_sql("SELECT * FROM complaints ORDER BY created_at DESC", conn)
    conn.close()

    for _, row in df.iterrows():
        with st.expander(f"Complaint ID: {row['id']} | Status: {row['status']}"):
            st.write(f"👤 Name: {row['name']}")
            st.write(f"📧 Email: {row['email']}")
            st.write(f"📂 Category: {row['category']}")
            st.write(f"📝 Description: {row['description']}")
            st.write(f"🕒 Created At: {row['created_at']}")

            new_status = st.selectbox(
                "Update Status",
                ["Open", "In Progress", "Closed"],
                index=["Open", "In Progress", "Closed"].index(row["status"]),
                key=row["id"]
            )

            if st.button("Update Status", key=f"btn{row['id']}"):
                conn = get_connection()
                cur = conn.cursor()
                cur.execute(
                    "UPDATE complaints SET status=%s WHERE id=%s",
                    (new_status, row["id"])
                )
                conn.commit()
                conn.close()
                st.success("Status updated successfully ✅")

# ---------------- Search Complaint ----------------
elif menu == "Search Complaint":
    st.subheader("🔍 Search Complaint by ID")

    complaint_id = st.number_input("Enter Complaint ID", min_value=1)

    if st.button("Search"):
        conn = get_connection()
        query = "SELECT * FROM complaints WHERE id=%s"
        df = pd.read_sql(query, conn, params=(complaint_id,))
        conn.close()

        if df.empty:
            st.error("❌ Complaint not found")
        else:
            row = df.iloc[0]
            st.success("Complaint Found ✅")
            st.write(row)
