import streamlit as st
from services.database import db

# Check authentication
if 'logged_in' not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to access this page")
    if st.button("Go to Login", icon=":material/login:"):
        st.switch_page("pages/Login.py")
    st.stop()

user = st.session_state.current_user

# Debug: Show user info
print(f"\n=== DASHBOARD DEBUG ===")
print(f"User: {user}")
print(f"user['id']: {user.get('id')} (type: {type(user.get('id'))})")
print("======================\n")

st.title(f"Welcome back, {user['username']}!")
st.markdown("### Your Learning Dashboard")

# Get user's uploads from database
user_uploads = db.get_user_uploads(user['id'])

# Stats
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Uploads", len(user_uploads))

with col2:
    total_lectures = sum(1 for u in user_uploads if u.get('lecture_id'))
    st.metric("Lectures Generated", total_lectures)

with col3:
    total_quizzes = sum(1 for u in user_uploads if u.get('quiz_id'))
    st.metric("Quizzes Created", total_quizzes)

st.divider()

# Quick Actions
st.markdown("### Quick Actions")
col1, col2 = st.columns(2)

with col1:
    if st.button("Upload New Material", icon=":material/upload:", use_container_width=True, type="primary"):
        st.switch_page("pages/Upload_New.py")

with col2:
    if st.button("View My Uploads", icon=":material/folder:", use_container_width=True):
        st.switch_page("pages/My_Uploads.py")

st.divider()

# Recent uploads
st.markdown("### Recent Uploads")
if user_uploads:
    # Show most recent 5 uploads
    recent = user_uploads[:5]
    for upload in recent:
        # Get unique ID (MongoDB uses _id, mock uses id)
        upload_id = upload.get('_id') or upload.get('id')

        with st.container():
            # Title and date
            st.markdown(f"**{upload['filename']}**")
            st.caption(f"Uploaded: {upload.get('date', 'Recently')}")

            # Buttons in a row
            button_cols = st.columns(3)

            with button_cols[0]:
                if upload.get('lecture_id'):
                    if st.button("Lecture", icon=":material/book:", key=f"lec_{upload_id}", use_container_width=True):
                        st.session_state.current_lecture_id = upload['lecture_id']
                        st.switch_page("pages/View_Lecture.py")

            with button_cols[1]:
                if upload.get('flashcard_id'):
                    if st.button("Flashcards", icon=":material/style:", key=f"flash_{upload_id}", use_container_width=True):
                        st.session_state.current_flashcard_id = upload['flashcard_id']
                        st.switch_page("pages/View_Flashcards.py")

            with button_cols[2]:
                if upload.get('quiz_id'):
                    if st.button("Quiz", icon=":material/quiz:", key=f"quiz_{upload_id}", use_container_width=True):
                        st.session_state.current_quiz_id = upload['quiz_id']
                        st.switch_page("pages/View_Quiz.py")

            st.divider()
else:
    st.info("No uploads yet. Upload your first study material to get started!")
    if st.button("Get Started", icon=":material/upload:", type="primary"):
        st.switch_page("pages/Upload_New.py")
