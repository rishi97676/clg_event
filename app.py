import pandas as pd
import streamlit as st

import event_storage as storage
import ui
from admin_dashboard import admin_dashboard
from student_dashboard import student_dashboard

st.set_page_config(page_title="College Event Management System", page_icon="🎓", layout="wide")
ui.load_css()


def login_tab():
    role = st.radio("Login as", ["Student", "Admin"], horizontal=True)
    with st.form(f"login_{role}"):
        if role == "Student":
            user_id = st.text_input("Registration Number")
        else:
            user_id = st.text_input("Username")
        password = st.text_input("Password", type="password")
        go = st.form_submit_button("Log in", use_container_width=True)

    if not go:
        return

    if role == "Admin":
        if user_id.strip() == storage.ADMIN_USERNAME and password == storage.ADMIN_PASSWORD:
            st.session_state.user = {"role": "admin", "id": "admin", "name": "Administrator"}
            st.rerun()
        else:
            st.error("Wrong admin username or password.")
        return

    students = storage.load_students()
    match = students[
        (students["reg_no"] == user_id.strip())
        & (students["password"] == storage.hash_text(password))
    ]
    if match.empty:
        st.error("Wrong registration number or password.")
    else:
        row = match.iloc[0]
        st.session_state.user = {"role": "student", "id": row["reg_no"], "name": row["full_name"]}
        st.rerun()


def signup_tab():
    with st.form("signup_form"):
        full_name = st.text_input("Full Name")
        c1, c2 = st.columns(2)
        reg_no = c1.text_input("Registration Number")
        department = c2.text_input("Department")
        email = st.text_input("E-mail")
        c3, c4 = st.columns(2)
        pwd = c3.text_input("Password", type="password")
        confirm = c4.text_input("Confirm Password", type="password")
        create = st.form_submit_button("Create account", use_container_width=True)

    if not create:
        return

    students = storage.load_students()
    if not full_name.strip() or not reg_no.strip() or not pwd:
        st.error("Name, registration number and password are required.")
    elif pwd != confirm:
        st.error("Passwords do not match.")
    elif len(pwd) < 4:
        st.error("Password must be at least 4 characters.")
    elif reg_no.strip() in students["reg_no"].values:
        st.error("This registration number is already registered.")
    else:
        new_row = pd.DataFrame([{
            "reg_no": reg_no.strip(),
            "full_name": full_name.strip(),
            "email": email.strip(),
            "department": department.strip(),
            "password": storage.hash_text(pwd),
        }])
        storage.save(pd.concat([students, new_row], ignore_index=True), storage.STUDENTS_FILE)
        st.success("Account created. You can now log in from the Login tab.")


def forgot_tab():
    with st.form("forgot_form"):
        reg_no = st.text_input("Registration Number")
        email = st.text_input("Registered E-mail")
        new_pwd = st.text_input("New Password", type="password")
        new_confirm = st.text_input("Confirm New Password", type="password")
        reset = st.form_submit_button("Reset password", use_container_width=True)

    if not reset:
        return

    students = storage.load_students()
    mask = (students["reg_no"] == reg_no.strip()) & (
        students["email"].str.lower() == email.strip().lower()
    )
    if not mask.any():
        st.error("Registration number and e-mail do not match any account.")
    elif new_pwd != new_confirm:
        st.error("Passwords do not match.")
    elif len(new_pwd) < 4:
        st.error("Password must be at least 4 characters.")
    else:
        students.loc[mask, "password"] = storage.hash_text(new_pwd)
        storage.save(students, storage.STUDENTS_FILE)
        st.success("Password changed. You can now log in.")


def login_page():
    ui.login_header()
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        tab_login, tab_signup, tab_forgot = st.tabs(["Login", "Sign Up", "Forgot Password"])
        with tab_login:
            login_tab()
        with tab_signup:
            signup_tab()
        with tab_forgot:
            forgot_tab()


def main():
    if "user" not in st.session_state:
        st.session_state.user = None

    user = st.session_state.user
    if user is None:
        login_page()
    elif user["role"] == "admin":
        admin_dashboard(user)
    else:
        student_dashboard(user)


main()
