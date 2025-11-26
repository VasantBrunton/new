import streamlit as st
from services.database import db

st.title("Register")

st.markdown("### Create your account")
st.markdown("Join Smart Lecture Notes to start learning smarter")

# Track registration success outside form
if 'registration_success' not in st.session_state:
    st.session_state.registration_success = False

# Show success message if registration was successful
if st.session_state.registration_success:
    st.success("Account created successfully!")
    st.info("Please login with your credentials")

    if st.button("Go to Login", icon=":material/login:", type="primary", use_container_width=True):
        st.session_state.registration_success = False  # Reset
        st.switch_page("pages/Login.py")
    st.stop()

with st.form("register_form"):
    username = st.text_input("Username", placeholder="Choose a username")
    email = st.text_input("Email", placeholder="Enter your email")
    password = st.text_input("Password", type="password", placeholder="Create a password")
    confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")

    col1, col2 = st.columns([1, 1])
    with col1:
        submit = st.form_submit_button("Register", use_container_width=True, type="primary")
    with col2:
        back_to_login = st.form_submit_button("Back to Login", use_container_width=True, type="secondary")

    if back_to_login:
        st.switch_page("pages/Login.py")

    if submit:
        # Validation
        if not username or not password or not email:
            st.error("All fields are required")
        elif password != confirm_password:
            st.error("Passwords don't match")
        elif len(password) < 6:
            st.error("Password must be at least 6 characters")
        else:
            # Check if username already exists
            existing_user = db.get_user(username)
            if existing_user:
                st.error("Username already exists")
            else:
                try:
                    # Create new user with hashed password
                    user_id = db.create_user(username, password, email)
                    st.session_state.registration_success = True
                    st.rerun()

                except Exception as e:
                    st.error(f"Registration failed: {str(e)}")

st.divider()
st.caption("Password will be securely hashed using bcrypt")
