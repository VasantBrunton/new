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
print(f"\n=== MY UPLOADS DEBUG ===")
print(f"User: {user}")
print(f"user['id']: {user.get('id')} (type: {type(user.get('id'))})")
print("========================\n")

st.title("My Uploads")
st.markdown("### Manage your study materials")

# Get user's uploads from database
user_uploads = db.get_user_uploads(user['id'])

# Header actions
col1, col2 = st.columns([3, 1])
with col2:
    if st.button("Upload New", icon=":material/upload:", use_container_width=True, type="primary"):
        st.switch_page("pages/Upload_New.py")

st.divider()

if not user_uploads:
    st.info("No uploads yet. Start by uploading your first study material!")
    if st.button("Upload Now", icon=":material/upload:", type="primary"):
        st.switch_page("pages/Upload_New.py")
else:
    # Display uploads with CRUD operations
    for upload in user_uploads:
        # Get unique ID (MongoDB uses _id, mock uses id)
        upload_id = upload.get('_id') or upload.get('id')

        with st.container():
            # Title and date
            st.markdown(f"### {upload['filename']}")
            st.caption(f"Uploaded: {upload.get('date', 'Recently')}")

            # Action buttons - 3 content buttons + delete
            button_cols = st.columns(4)

            with button_cols[0]:
                if upload.get('lecture_id'):
                    if st.button("Lecture", icon=":material/book:", key=f"view_lec_{upload_id}", use_container_width=True):
                        st.session_state.current_lecture_id = upload['lecture_id']
                        st.switch_page("pages/View_Lecture.py")

            with button_cols[1]:
                if upload.get('flashcard_id'):
                    if st.button("Flashcards", icon=":material/style:", key=f"view_flash_{upload_id}", use_container_width=True):
                        st.session_state.current_flashcard_id = upload['flashcard_id']
                        st.switch_page("pages/View_Flashcards.py")

            with button_cols[2]:
                if upload.get('quiz_id'):
                    if st.button("Quiz", icon=":material/quiz:", key=f"view_quiz_{upload_id}", use_container_width=True):
                        st.session_state.current_quiz_id = upload['quiz_id']
                        st.switch_page("pages/View_Quiz.py")

            with button_cols[3]:
                # Delete button
                if st.button("Delete", icon=":material/delete:", key=f"delete_{upload_id}", use_container_width=True):
                    db.delete_upload(upload_id)
                    st.rerun()

            st.divider()
