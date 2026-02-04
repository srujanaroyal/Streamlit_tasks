import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- DATABASE CONNECTION ----------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="123456",   # change if needed
    database="student_db"
)
cursor = conn.cursor()

st.title("🎓 Student Performance Management System")

menu = st.sidebar.selectbox(
    "Menu",
    [
        "Add Student",
        "View Students",
        "Update Marks",
        "Delete Student",
        "Analysis & Visualization"
    ]
)

# ---------------- ADD STUDENT ----------------
if menu == "Add Student":
    st.subheader("➕ Add Student")

    name = st.text_input("Name")
    age = st.number_input("Age", min_value=1)
    subject = st.text_input("Subject")
    marks = st.number_input("Marks", min_value=0, max_value=100)

    if st.button("Add"):
        cursor.execute(
            "INSERT INTO students (name, age, subject, marks) VALUES (%s,%s,%s,%s)",
            (name, age, subject, marks)
        )
        conn.commit()
        st.success("Student added successfully!")

# ---------------- VIEW STUDENTS ----------------
elif menu == "View Students":
    st.subheader("📋 All Students")

    df = pd.read_sql("SELECT * FROM students", conn)

    if not df.empty:
        df["Status"] = df["marks"].apply(lambda x: "Pass" if x >= 40 else "Fail")
        st.dataframe(df)
    else:
        st.warning("No records found")

# ---------------- UPDATE MARKS ----------------
elif menu == "Update Marks":
    st.subheader("✏️ Update Student Marks")

    student_id = st.number_input("Student ID", min_value=1)
    new_marks = st.number_input("New Marks", min_value=0, max_value=100)

    if st.button("Update"):
        cursor.execute(
            "UPDATE students SET marks=%s WHERE id=%s",
            (new_marks, student_id)
        )
        conn.commit()
        st.success("Marks updated!")

# ---------------- DELETE STUDENT ----------------
elif menu == "Delete Student":
    st.subheader("🗑️ Delete Student")

    student_id = st.number_input("Student ID to Delete", min_value=1)

    if st.button("Delete"):
        cursor.execute("DELETE FROM students WHERE id=%s", (student_id,))
        conn.commit()
        st.success("Student deleted!")

# ---------------- ANALYSIS & VISUALIZATION ----------------
elif menu == "Analysis & Visualization":
    st.subheader("📊 Analysis")

    df = pd.read_sql("SELECT * FROM students", conn)

    if df.empty:
        st.warning("No data available")
    else:
        # Pass / Fail
        df["Status"] = df["marks"].apply(lambda x: "Pass" if x >= 40 else "Fail")

        avg_marks = df["marks"].mean()
        pass_percentage = (df["Status"] == "Pass").mean() * 100
        top_scorer = df.loc[df["marks"].idxmax()]

        st.metric("Average Marks", round(avg_marks, 2))
        st.metric("Pass Percentage", f"{round(pass_percentage, 2)}%")
        st.success(f"🏆 Top Scorer: {top_scorer['name']} ({top_scorer['marks']})")

        # -------- Bar Chart: Subject vs Average Marks --------
        subject_avg = df.groupby("subject")["marks"].mean()

        fig1, ax1 = plt.subplots()
        subject_avg.plot(kind="bar", ax=ax1)
        ax1.set_ylabel("Average Marks")
        ax1.set_title("Subject vs Average Marks")
        st.pyplot(fig1)

        # -------- Pie Chart: Pass/Fail --------
        status_count = df["Status"].value_counts()

        fig2, ax2 = plt.subplots()
        ax2.pie(status_count, labels=status_count.index, autopct="%1.1f%%")
        ax2.set_title("Pass / Fail Ratio")
        st.pyplot(fig2)
