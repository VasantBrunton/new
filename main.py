import streamlit as st
from config import config
from services.database import db

st.set_page_config(
    page_title="Smart Lecture Notes",
    page_icon=":material/school:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Hide Streamlit's default UI elements
hide_streamlit_style = """
    <style>
    /* Hide hamburger menu */
    #MainMenu {visibility: hidden;}

    /* Hide footer */
    footer {visibility: hidden;}

    /* Hide header */
    header {visibility: hidden;}

    /* Reduce top padding */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 0rem;
    }

    /* Mobile viewport */
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    </style>
"""

st.markdown(hide_streamlit_style, unsafe_allow_html=True)

# Load custom CSS
with open("stylesheet.css") as f:
    css = f.read()

st.markdown(f'<style>{css}</style>', unsafe_allow_html=True)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'current_user' not in st.session_state:
    st.session_state.current_user = None

# Check database connection status and show in sidebar
with st.sidebar:
    st.markdown("### System Status")
    status = config.get_status()

    if status['using_mock']:
        st.warning("**Mock Mode Active**", icon=":material/warning:")
        st.info("Data will reset on restart", icon=":material/refresh:")
        st.info("Login with demo/demo123 to try it out", icon=":material/info:")

        if not status['mongodb']:
            st.info("Add MongoDB to .env for persistence", icon=":material/storage:")
        if not status['openai']:
            st.info("Add OpenAI key for real AI", icon=":material/psychology:")
    else:
        st.success("**Production Mode**", icon=":material/check_circle:")
        if status['mongodb']:
            st.success("MongoDB: Connected", icon=":material/storage:")
        if status['openai']:
            st.success("AI: Configured", icon=":material/psychology:")
        else:
            st.warning("AI: Using mock data", icon=":material/psychology:")

    st.divider()

# Define navigation based on login status
if st.session_state.logged_in:
    # Logged in navigation
    pages = [
        st.Page("pages/Dashboard.py", title="Dashboard", icon=":material/home:"),
        st.Page("pages/My_Uploads.py", title="My Uploads", icon=":material/folder:"),
        st.Page("pages/Upload_New.py", title="Upload", icon=":material/upload:"),
        st.Page("pages/Lectures.py", title="Lectures", icon=":material/book:"),
        st.Page("pages/Flashcards.py", title="Flashcards", icon=":material/style:"),
        st.Page("pages/Quizzes.py", title="Quizzes", icon=":material/quiz:"),
        st.Page("pages/View_Lecture.py"),
        st.Page("pages/View_Flashcards.py"),
        st.Page("pages/View_Quiz.py"),
    ]

    # Logout button in sidebar
    with st.sidebar:
        st.divider()
        st.markdown(f"**{st.session_state.current_user['username']}**")
        if st.button("Logout", use_container_width=True, icon=":material/logout:"):
            st.session_state.logged_in = False
            st.session_state.current_user = None
            st.rerun()

else:
    # Not logged in navigation
    pages = [
        st.Page("pages/Login.py", title="Login", icon=":material/login:"),
        st.Page("pages/Register.py", title="Register", icon=":material/person_add:"),
    ]

# Create navigation
pg = st.navigation(pages)
pg.run()
