import streamlit as st
from services.database import db

# Check authentication
if 'logged_in' not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to access this page")
    if st.button("Go to Login", icon=":material/login:"):
        st.switch_page("pages/Login.py")
    st.stop()

user = st.session_state.current_user

# Check if flashcard ID is set
if 'current_flashcard_id' not in st.session_state or st.session_state.current_flashcard_id is None:
    st.error("No flashcards selected")
    if st.button("Go to Flashcards", icon=":material/style:"):
        st.switch_page("pages/Flashcards.py")
    st.stop()

flashcard_id = st.session_state.current_flashcard_id
flashcard_set = db.get_flashcards(flashcard_id)

if not flashcard_set:
    st.error("Flashcards not found")
    if st.button("Go to Flashcards", icon=":material/style:"):
        st.switch_page("pages/Flashcards.py")
    st.stop()

# Initialize state
if 'card_index' not in st.session_state:
    st.session_state.card_index = 0
if 'show_answer' not in st.session_state:
    st.session_state.show_answer = False

# Back button
col1, col2 = st.columns([1, 1])
with col1:
    if st.button("Back to Flashcards", icon=":material/arrow_back:", use_container_width=True, key="back_to_flashcards"):
        st.switch_page("pages/Flashcards.py")
with col2:
    if st.button("My Uploads", icon=":material/folder:", use_container_width=True, key="my_uploads_flashcards"):
        st.switch_page("pages/My_Uploads.py")

st.title("Flashcards")
st.markdown(f"### {flashcard_set['title']}")

cards = flashcard_set['cards']
current_card = cards[st.session_state.card_index]

# Progress
st.progress((st.session_state.card_index + 1) / len(cards))
st.caption(f"Card {st.session_state.card_index + 1} of {len(cards)}")

st.divider()

# Card display
card_container = st.container()
with card_container:
    if st.session_state.show_answer:
        # Show answer
        st.markdown(
            f"""
            <div style='
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 40px;
                border-radius: 15px;
                min-height: 250px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            '>
                <h3 style='color: white; margin-bottom: 20px;'>Answer</h3>
                <p style='color: white; font-size: 20px; line-height: 1.6;'>{current_card['answer']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        # Show question
        st.markdown(
            f"""
            <div style='
                background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
                padding: 40px;
                border-radius: 15px;
                min-height: 250px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            '>
                <h3 style='color: white; margin-bottom: 20px;'>Question</h3>
                <p style='color: white; font-size: 20px; line-height: 1.6;'>{current_card['question']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

st.divider()

# Controls
col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    if st.button("Previous", icon=":material/arrow_back:", use_container_width=True, disabled=st.session_state.card_index == 0):
        st.session_state.card_index -= 1
        st.session_state.show_answer = False
        st.rerun()

with col2:
    flip_text = "Show Question" if st.session_state.show_answer else "Show Answer"
    flip_icon = ":material/flip_to_front:" if st.session_state.show_answer else ":material/flip_to_back:"
    if st.button(flip_text, icon=flip_icon, use_container_width=True):
        st.session_state.show_answer = not st.session_state.show_answer
        st.rerun()

with col3:
    if st.button("Next", icon=":material/arrow_forward:", use_container_width=True, disabled=st.session_state.card_index == len(cards) - 1):
        st.session_state.card_index += 1
        st.session_state.show_answer = False
        st.rerun()

# Reset button
st.divider()
if st.button("Restart Flashcards", icon=":material/refresh:", use_container_width=True):
    st.session_state.card_index = 0
    st.session_state.show_answer = False
    st.rerun()
