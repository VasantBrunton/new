import streamlit as st
from services.database import db

# Check authentication
if 'logged_in' not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to access this page")
    if st.button("Go to Login", icon=":material/login:"):
        st.switch_page("pages/Login.py")
    st.stop()

user = st.session_state.current_user

st.title("My Flashcards")
st.markdown("### All your flashcard sets")

# Get all user uploads that have flashcards
user_uploads = db.get_user_uploads(user['id'])
flashcard_uploads = [u for u in user_uploads if u.get('flashcard_id')]

if not flashcard_uploads:
    st.info("No flashcards yet. Upload study materials to generate flashcards!")
    if st.button("Upload Now", icon=":material/upload:", type="primary"):
        st.switch_page("pages/Upload_New.py")
else:
    for upload in flashcard_uploads:
        upload_id = upload.get('_id') or upload.get('id')

        with st.container():
            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(f"**{upload['filename']}**")
                st.caption(f"Uploaded: {upload.get('date', 'Recently')}")

            with col2:
                if st.button("Study", key=f"study_{upload_id}", use_container_width=True, type="primary"):
                    st.session_state.current_flashcard_id = upload['flashcard_id']
                    # Reset flashcard state
                    st.session_state.card_index = 0
                    st.session_state.show_answer = False
                    st.switch_page("pages/View_Flashcards.py")

            st.divider()
