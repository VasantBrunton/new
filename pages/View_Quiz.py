import streamlit as st
from services.database import db

# Check authentication
if 'logged_in' not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to access this page")
    if st.button("Go to Login", icon=":material/login:"):
        st.switch_page("pages/Login.py")
    st.stop()

user = st.session_state.current_user

# Check if quiz ID is set
if 'current_quiz_id' not in st.session_state or st.session_state.current_quiz_id is None:
    st.error("No quiz selected")
    if st.button("Go to Quizzes", icon=":material/quiz:"):
        st.switch_page("pages/Quizzes.py")
    st.stop()

quiz_id = st.session_state.current_quiz_id
quiz = db.get_quiz(quiz_id)

if not quiz:
    st.error("Quiz not found")
    if st.button("Go to Quizzes", icon=":material/quiz:"):
        st.switch_page("pages/Quizzes.py")
    st.stop()

# Initialize quiz state
if 'quiz_started' not in st.session_state:
    st.session_state.quiz_started = False
if 'quiz_answers' not in st.session_state:
    st.session_state.quiz_answers = {}
if 'quiz_submitted' not in st.session_state:
    st.session_state.quiz_submitted = False

# Back button
col1, col2 = st.columns([1, 1])
with col1:
    if st.button("Back to Quizzes", icon=":material/arrow_back:", use_container_width=True, key="back_to_quizzes"):
        st.session_state.quiz_started = False
        st.session_state.quiz_answers = {}
        st.session_state.quiz_submitted = False
        st.switch_page("pages/Quizzes.py")
with col2:
    if st.button("My Uploads", icon=":material/folder:", use_container_width=True, key="my_uploads_quiz"):
        st.session_state.quiz_started = False
        st.session_state.quiz_answers = {}
        st.session_state.quiz_submitted = False
        st.switch_page("pages/My_Uploads.py")

st.title("Quiz")
st.markdown(f"### {quiz['title']}")

st.divider()

if not st.session_state.quiz_started:
    # Quiz intro
    st.markdown(f"**Questions:** {len(quiz['questions'])}")
    st.markdown("**Time:** Untimed")
    st.markdown("**Instructions:** Select the best answer for each question.")

    if st.button("Start Quiz", icon=":material/play_arrow:", use_container_width=True, type="primary"):
        st.session_state.quiz_started = True
        st.rerun()

elif not st.session_state.quiz_submitted:
    # Quiz in progress
    st.markdown("Answer all questions and submit when ready.")
    st.divider()

    for i, question in enumerate(quiz['questions']):
        st.markdown(f"#### Question {i + 1}")
        st.markdown(question['question'])

        # Get default index if answer was already selected
        default_index = st.session_state.quiz_answers.get(i, None)

        answer = st.radio(
            "Select your answer:",
            question['options'],
            key=f"q_{i}",
            index=default_index
        )

        # Store answer if one was selected
        if answer is not None:
            st.session_state.quiz_answers[i] = question['options'].index(answer)

        st.divider()

    # Submit button
    if len(st.session_state.quiz_answers) == len(quiz['questions']):
        if st.button("Submit Quiz", icon=":material/check_circle:", use_container_width=True, type="primary"):
            st.session_state.quiz_submitted = True
            st.rerun()
    else:
        st.warning("Please answer all questions before submitting.")

else:
    # Quiz results
    st.success("Quiz Completed!")

    # Calculate score
    correct = 0
    total = len(quiz['questions'])

    for i, question in enumerate(quiz['questions']):
        if st.session_state.quiz_answers.get(i) == question['correct']:
            correct += 1

    score_percent = (correct / total) * 100

    # Display score
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            f"""
            <div style='
                background: linear-gradient(135deg, #10b981 0%, #059669 100%);
                padding: 30px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            '>
                <h2 style='color: white; margin: 0;'>Your Score</h2>
                <h1 style='color: white; font-size: 48px; margin: 10px 0;'>{correct}/{total}</h1>
                <p style='color: white; font-size: 24px; margin: 0;'>{score_percent:.0f}%</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # Review answers
    st.markdown("### Review Your Answers")

    for i, question in enumerate(quiz['questions']):
        user_answer = st.session_state.quiz_answers.get(i)
        correct_answer = question['correct']
        is_correct = user_answer == correct_answer

        with st.container():
            if is_correct:
                st.success(f"Question {i + 1}: Correct")
            else:
                st.error(f"Question {i + 1}: Incorrect")

            st.markdown(f"**{question['question']}**")
            st.markdown(f"Your answer: {question['options'][user_answer]}")

            if not is_correct:
                st.markdown(f"Correct answer: {question['options'][correct_answer]}")

            st.divider()

    # Retake button
    if st.button("Retake Quiz", icon=":material/refresh:", use_container_width=True):
        st.session_state.quiz_started = False
        st.session_state.quiz_answers = {}
        st.session_state.quiz_submitted = False
        st.rerun()
