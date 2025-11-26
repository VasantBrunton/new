import streamlit as st
from services.database import db

# Check authentication
if 'logged_in' not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to access this page")
    if st.button("Go to Login", icon=":material/login:"):
        st.switch_page("pages/Login.py")
    st.stop()

user = st.session_state.current_user

# Check if lecture ID is set
if 'current_lecture_id' not in st.session_state or st.session_state.current_lecture_id is None:
    st.error("No lecture selected")
    if st.button("Go to Lectures", icon=":material/book:"):
        st.switch_page("pages/Lectures.py")
    st.stop()

lecture_id = st.session_state.current_lecture_id
lecture = db.get_lecture(lecture_id)

if not lecture:
    st.error("Lecture not found")
    if st.button("Go to Lectures", icon=":material/book:"):
        st.switch_page("pages/Lectures.py")
    st.stop()

# Back button
col1, col2 = st.columns([1, 1])
with col1:
    if st.button("Back to Lectures", icon=":material/arrow_back:", use_container_width=True, key="back_to_lectures_top"):
        st.switch_page("pages/Lectures.py")
with col2:
    if st.button("My Uploads", icon=":material/folder:", use_container_width=True, key="my_uploads_top"):
        st.switch_page("pages/My_Uploads.py")

st.title("Lecture Notes")
st.markdown(f"### {lecture['title']}")

st.divider()

# Display lecture content
st.markdown(lecture['content'])

st.divider()

# Footer actions - find related content from same upload
user = st.session_state.current_user
user_uploads = db.get_user_uploads(user['id'])

# Find the upload that contains this lecture
current_upload = None
for upload in user_uploads:
    if upload.get('lecture_id') == lecture_id:
        current_upload = upload
        break

if current_upload:
    col1, col2, col3 = st.columns(3)

    with col1:
        if current_upload.get('flashcard_id'):
            if st.button("View Flashcards", icon=":material/style:", use_container_width=True, key="view_flashcards_bottom"):
                st.session_state.current_flashcard_id = current_upload['flashcard_id']
                st.switch_page("pages/View_Flashcards.py")

    with col2:
        if current_upload.get('quiz_id'):
            if st.button("Take Quiz", icon=":material/quiz:", use_container_width=True, key="take_quiz_bottom"):
                st.session_state.current_quiz_id = current_upload['quiz_id']
                st.switch_page("pages/View_Quiz.py")

    with col3:
        if st.button("My Uploads", icon=":material/folder:", use_container_width=True, key="my_uploads_bottom"):
            st.switch_page("pages/My_Uploads.py")
