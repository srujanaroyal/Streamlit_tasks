import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date

# ---------- DB Connection ----------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="123456",   # change if needed
    database="student_portal"
)
cursor = conn.cursor()

st.set_page_config(page_title="Student Portal", layout="wide")
st.title("🎓 Student Attendance & Marks Portal")

# ---------- Sidebar ----------
menu = st.sidebar.selectbox(
    "Menu",
    [
        "Add Student",
        "Mark Attendance",
        "Add Marks",
        "View Attendance",
        "View Performance"
    ]
)

# ---------- Add Student ----------
if menu == "Add Student":
    st.subheader("➕ Add Student")

    with st.form("student_form"):
        roll = st.number_input("Roll No", step=1)
        name = st.text_input("Student Name")
        class_name = st.selectbox("Class", ["10", "11", "12"])
        submit = st.form_submit_button("Add Student")

        if submit:
            try:
                cursor.execute(
                    "INSERT INTO students (roll_no, name, class) VALUES (%s,%s,%s)",
                    (roll, name, class_name)
                )
                conn.commit()
                st.success("Student added successfully!")
            except:
                st.error("Roll number already exists")

# ---------- Mark Attendance ----------
elif menu == "Mark Attendance":
    st.subheader("📅 Mark Attendance")

    cursor.execute("SELECT id, name FROM students")
    students = cursor.fetchall()

    student = st.selectbox("Select Student", students, format_func=lambda x: x[1])
    status = st.radio("Status", ["Present", "Absent"])

    if st.button("Mark Attendance"):
        cursor.execute(
            "INSERT INTO attendance (student_id, date, status) VALUES (%s,%s,%s)",
            (student[0], date.today(), status)
        )
        conn.commit()
        st.success("Attendance marked")

# ---------- Add Marks ----------
elif menu == "Add Marks":
    st.subheader("📝 Add Marks")

    cursor.execute("SELECT id, name FROM students")
    students = cursor.fetchall()

    student = st.selectbox("Student", students, format_func=lambda x: x[1])
    subject = st.selectbox("Subject", ["Maths", "Science", "English"])
    marks = st.number_input("Marks", 0, 100)

    if st.button("Save Marks"):
        cursor.execute(
            "INSERT INTO marks (student_id, subject, marks) VALUES (%s,%s,%s)",
            (student[0], subject, marks)
        )
        conn.commit()
        st.success("Marks added")

# ---------- View Attendance ----------
elif menu == "View Attendance":
    st.subheader("📊 Attendance History")

    query = """
    SELECT s.roll_no, s.name, a.date, a.status
    FROM attendance a
    JOIN students s ON a.student_id = s.id
    """
    df = pd.read_sql(query, conn)
    st.dataframe(df)

# ---------- View Performance ----------
elif menu == "View Performance":
    st.subheader("📈 Student Performance")

    query = """
    SELECT s.name, COUNT(a.id) AS total_days,
           SUM(a.status='Present') AS present_days
    FROM students s
    LEFT JOIN attendance a ON s.id = a.student_id
    GROUP BY s.id
    """
    df = pd.read_sql(query, conn)
    df["Attendance %"] = (df["present_days"] / df["total_days"]) * 100
    st.dataframe(df)

    marks_q = """
    SELECT s.name, AVG(m.marks) AS avg_marks
    FROM students s
    LEFT JOIN marks m ON s.id = m.student_id
    GROUP BY s.id
    """
    marks_df = pd.read_sql(marks_q, conn)
    marks_df["Result"] = marks_df["avg_marks"].apply(
        lambda x: "Pass" if x >= 40 else "Fail"
    )

    st.subheader("🎯 Results")
    st.dataframe(marks_df)
