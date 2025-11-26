import streamlit as st
from services.database import db

st.title("Login")

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'current_user' not in st.session_state:
    st.session_state.current_user = None

# If already logged in, redirect
if st.session_state.logged_in:
    st.success("You're already logged in!")
    if st.button("Go to Dashboard", icon=":material/home:"):
        st.switch_page("pages/Dashboard.py")
    st.stop()

# Login form
st.markdown("### Welcome back!")
st.markdown("Sign in to continue to Smart Lecture Notes")

with st.form("login_form"):
    username = st.text_input("Username", placeholder="Enter your username")
    password = st.text_input("Password", type="password", placeholder="Enter your password")

    col1, col2 = st.columns([1, 1])
    with col1:
        submit = st.form_submit_button("Login", use_container_width=True, type="primary")
    with col2:
        register = st.form_submit_button("Create Account", use_container_width=True, type="secondary")

    if register:
        st.switch_page("pages/Register.py")

    if submit:
        if not username or not password:
            st.error("Please enter both username and password")
        else:
            # Authenticate user with bcrypt password verification
            user = db.authenticate_user(username, password)

            if user:
                st.session_state.logged_in = True
                st.session_state.current_user = user
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password")

st.divider()
st.caption("Demo credentials: username: `demo` / password: `demo123`")
