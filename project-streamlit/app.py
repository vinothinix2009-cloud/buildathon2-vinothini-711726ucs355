
import streamlit as st
import pandas as pd
import os
from datetime import date

# Page Configuration
st.set_page_config(
    page_title="Smart Attendance System",
    page_icon="📚",
    layout="wide"
)

# File Names
STUDENT_FILE = "students.csv"
ATTENDANCE_FILE = "attendance.csv"

# Create CSV files if not available
if not os.path.exists(STUDENT_FILE):
    pd.DataFrame(columns=["Roll No", "Name", "Department"]).to_csv(
        STUDENT_FILE, index=False
    )

if not os.path.exists(ATTENDANCE_FILE):
    pd.DataFrame(columns=["Roll No", "Name", "Date", "Status"]).to_csv(
        ATTENDANCE_FILE, index=False
    )

# Load Data
students = pd.read_csv(STUDENT_FILE)
attendance = pd.read_csv(ATTENDANCE_FILE)

# Title
st.title("📚 Smart Attendance System")
st.write("Manage and track student attendance easily.")

st.divider()

# Sidebar
menu = st.sidebar.selectbox(
    "Select Menu",
    ["Home", "Add Student", "Mark Attendance",
     "View Attendance", "Attendance Report"]
)

# Home Page
if menu == "Home":

    st.header("Welcome to Smart Attendance System")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Students", len(students))
    col2.metric("Present Records", len(attendance[attendance["Status"] == "Present"]))
    col3.metric("Absent Records", len(attendance[attendance["Status"] == "Absent"]))

    st.info("Use the sidebar to manage student attendance.")

# Add Student
elif menu == "Add Student":

    st.header("Add New Student")

    with st.form("student_form"):

        roll = st.text_input("Roll Number")
        name = st.text_input("Student Name")
        department = st.text_input("Department")

        submit = st.form_submit_button("Add Student")

        if submit:

            if roll and name and department:

                if roll in students["Roll No"].astype(str).values:
                    st.error("Roll Number already exists!")

                else:
                    new_student = pd.DataFrame([{
                        "Roll No": roll,
                        "Name": name,
                        "Department": department
                    }])

                    students = pd.concat(
                        [students, new_student],
                        ignore_index=True
                    )

                    students.to_csv(STUDENT_FILE, index=False)

                    st.success("Student Added Successfully!")

            else:
                st.warning("Please fill all the fields.")

# Mark Attendance
elif menu == "Mark Attendance":

    st.header("Mark Student Attendance")

    if students.empty:
        st.warning("Please add students first.")

    else:

        selected_date = st.date_input("Select Date", date.today())

        attendance_data = students[["Roll No", "Name"]].copy()

        attendance_data["Status"] = "Present"

        edited_data = st.data_editor(
            attendance_data,
            hide_index=True,
            disabled=["Roll No", "Name"],
            column_config={
                "Status": st.column_config.SelectboxColumn(
                    "Status",
                    options=["Present", "Absent"],
                    required=True
                )
            }
        )

        if st.button("Save Attendance"):

            new_records = []

            for _, row in edited_data.iterrows():

                new_records.append({
                    "Roll No": row["Roll No"],
                    "Name": row["Name"],
                    "Date": str(selected_date),
                    "Status": row["Status"]
                })

            new_attendance = pd.DataFrame(new_records)

            # Replace previous attendance for selected date
            attendance = attendance[
                attendance["Date"].astype(str) != str(selected_date)
            ]

            attendance = pd.concat(
                [attendance, new_attendance],
                ignore_index=True
            )

            attendance.to_csv(ATTENDANCE_FILE, index=False)

            st.success("Attendance Saved Successfully!")

# View Attendance
elif menu == "View Attendance":

    st.header("View Attendance")

    if attendance.empty:
        st.warning("No attendance records found.")

    else:

        st.dataframe(attendance, use_container_width=True)

# Attendance Report
elif menu == "Attendance Report":

    st.header("Student Attendance Report")

    if attendance.empty:
        st.warning("No attendance records found.")

    else:

        report = attendance.groupby("Roll No").agg(
            Student_Name=("Name", "first"),
            Total_Days=("Status", "count"),
            Present_Days=("Status", lambda x: (x == "Present").sum())
        ).reset_index()

        report["Attendance Percentage"] = (
            report["Present_Days"] / report["Total_Days"] * 100
        ).round(2)

        st.dataframe(report, use_container_width=True)

        csv = report.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Attendance Report",
            data=csv,
            file_name="attendance_report.csv",
            mime="text/csv"
        )

# Footer
st.divider()
st.caption("Smart Attendance System | Python & Streamlit")