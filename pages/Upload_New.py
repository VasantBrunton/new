import streamlit as st
import time
from services.database import db
from services.ai_service import ai_service
from services.pdf_extractor import extract_text_from_file, get_text_preview

# Check authentication
if 'logged_in' not in st.session_state or not st.session_state.logged_in:
    st.warning("Please login to access this page")
    if st.button("Go to Login", icon=":material/login:"):
        st.switch_page("pages/Login.py")
    st.stop()

user = st.session_state.current_user

# Initialize generation state if not present
if 'generation_complete' not in st.session_state:
    st.session_state.generation_complete = False
if 'is_generating' not in st.session_state:
    st.session_state.is_generating = False
if 'generation_data' not in st.session_state:
    st.session_state.generation_data = None

# Initialize file cache for extracted text
if 'cached_filename' not in st.session_state:
    st.session_state.cached_filename = None
if 'cached_content' not in st.session_state:
    st.session_state.cached_content = None

# Show loading overlay at the TOP if generating
if st.session_state.is_generating:
    with st.status("Generating AI content...", expanded=True):
        st.write("Please wait while we generate your content...")
        st.write("This may take a minute or two depending on the content length.")

        # Perform the actual generation
        try:
            gen_data = st.session_state.generation_data
            content_text = gen_data['content']
            filename = gen_data['filename']
            gen_lecture = gen_data['gen_lecture']
            gen_flashcards = gen_data['gen_flashcards']
            gen_quiz = gen_data['gen_quiz']

            lecture_id = None
            flashcard_id = None
            quiz_id = None

            # Generate lecture
            if gen_lecture:
                st.write("→ Generating lecture summary...")
                lecture_content = ai_service.generate_lecture_summary(content_text, filename)
                lecture_data = {
                    'title': filename,
                    'content': lecture_content,
                    'user_id': user['id']
                }
                lecture_id = db.save_lecture(lecture_data)
                st.write("[OK] Lecture summary created")

            # Generate flashcards
            if gen_flashcards:
                st.write("→ Creating flashcards...")
                cards = ai_service.generate_flashcards(content_text, filename)
                flashcard_data = {
                    'title': filename,
                    'cards': cards,
                    'user_id': user['id']
                }
                flashcard_id = db.save_flashcards(flashcard_data)
                st.write("[OK] Flashcards created")

            # Generate quiz
            if gen_quiz:
                st.write("→ Building quiz...")
                questions = ai_service.generate_quiz(content_text, filename)
                quiz_data = {
                    'title': filename,
                    'questions': questions,
                    'user_id': user['id']
                }
                quiz_id = db.save_quiz(quiz_data)
                st.write("[OK] Quiz created")

            # Create upload record
            st.write("→ Saving to database...")
            upload_record = {
                'user_id': user['id'],
                'filename': filename,
                'date': time.strftime('%Y-%m-%d %H:%M'),
                'lecture_id': lecture_id,
                'flashcard_id': flashcard_id,
                'quiz_id': quiz_id
            }
            db.create_upload(upload_record)
            st.write("[OK] Saved successfully")

            # Store IDs in session state for navigation
            if lecture_id:
                st.session_state.current_lecture_id = lecture_id
            if flashcard_id:
                st.session_state.current_flashcard_id = flashcard_id
            if quiz_id:
                st.session_state.current_quiz_id = quiz_id

            # Set flags
            st.session_state.generation_complete = True
            st.session_state.generated_content = {
                'lecture': lecture_id,
                'flashcard': flashcard_id,
                'quiz': quiz_id
            }
            st.session_state.is_generating = False
            st.rerun()

        except Exception as e:
            st.session_state.is_generating = False
            st.error(f"Generation failed: {str(e)}")
            st.info("Please check your API configuration or try again")
            st.stop()

st.title("Upload Study Material")
st.markdown("Upload files or paste text to generate AI-powered study content")

# Check if generation was just completed
if st.session_state.generation_complete:
    st.success("Content generated successfully!")

    st.markdown("### View Generated Content")

    generated = st.session_state.get('generated_content', {})

    # Display buttons vertically for better layout
    if generated.get('lecture'):
        if st.button("View Lecture", use_container_width=True, icon=":material/book:", type="primary"):
            st.session_state.generation_complete = False
            st.switch_page("pages/View_Lecture.py")

    if generated.get('flashcard'):
        if st.button("Study Flashcards", use_container_width=True, icon=":material/style:", type="primary"):
            st.session_state.generation_complete = False
            st.switch_page("pages/View_Flashcards.py")

    if generated.get('quiz'):
        if st.button("Take Quiz", use_container_width=True, icon=":material/quiz:", type="primary"):
            st.session_state.generation_complete = False
            st.switch_page("pages/View_Quiz.py")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Upload Another", use_container_width=True, icon=":material/upload:"):
            st.session_state.generation_complete = False
            # Clear cached file content for new upload
            st.session_state.cached_filename = None
            st.session_state.cached_content = None
            st.rerun()
    with col2:
        if st.button("View All Uploads", use_container_width=True, icon=":material/folder:"):
            st.session_state.generation_complete = False
            st.switch_page("pages/My_Uploads.py")

    st.stop()

# Tabs for upload method
upload_method = st.radio(
    "Choose upload method:",
    ["Upload File", "Paste Text"],
    horizontal=True,
    label_visibility="collapsed"
)

content_text = None
filename = None

if upload_method == "Upload File":
    # Max file size in bytes (50MB)
    MAX_FILE_SIZE = 50 * 1024 * 1024

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['pdf', 'txt', 'docx'],
        help="Supported formats: PDF, TXT, DOCX (max 50MB)"
    )

    if uploaded_file is not None:
        # Check file size
        file_size = uploaded_file.size
        file_size_mb = file_size / (1024 * 1024)

        if file_size > MAX_FILE_SIZE:
            st.error(f"File too large: {file_size_mb:.1f}MB. Maximum size is 50MB.")
            st.info("Try uploading a smaller file or paste the text directly instead.")
            content_text = None
        else:
            st.success(f"File uploaded: {uploaded_file.name} ({file_size_mb:.1f}MB)")
            filename = uploaded_file.name

            # Check if we already extracted this file
            if st.session_state.cached_filename == uploaded_file.name and st.session_state.cached_content:
                # Use cached content - no need to re-extract
                content_text = st.session_state.cached_content

                # Show preview
                with st.expander("Preview extracted text"):
                    st.text(get_text_preview(content_text, 1000))

                st.info(f"Extracted {len(content_text)} characters")
            else:
                # Extract text with progress indicator (only for new files)
                try:
                    with st.spinner("Extracting text from file..."):
                        content_text = extract_text_from_file(uploaded_file)

                    if content_text.startswith("Error"):
                        st.error(content_text)
                        content_text = None
                    elif len(content_text.strip()) == 0:
                        st.error("No text could be extracted from this file")
                        st.info("Try a different file or paste the text directly")
                        content_text = None
                    else:
                        # Cache the extracted content
                        st.session_state.cached_filename = uploaded_file.name
                        st.session_state.cached_content = content_text

                        # Show preview
                        with st.expander("Preview extracted text"):
                            st.text(get_text_preview(content_text, 1000))

                        st.info(f"Extracted {len(content_text)} characters")

                except Exception as e:
                    st.error(f"Error processing file: {str(e)}")
                    st.info("Try uploading a different file or paste the text directly")
                    content_text = None

else:
    # Paste text option
    filename = st.text_input(
        "Title for this content",
        placeholder="e.g., Chapter 5 - Quantum Physics"
    )

    content_text = st.text_area(
        "Paste your study material here",
        height=300,
        placeholder="Paste lecture notes, textbook content, or any study material..."
    )

    if content_text:
        st.info(f"{len(content_text)} characters entered")

# Only show generation options if we have content
if content_text and filename:
    st.divider()

    # Generation options
    st.markdown("### Generate Content")
    col1, col2, col3 = st.columns(3)

    with col1:
        gen_lecture = st.checkbox("Lecture Summary", value=True, help="AI-generated summary")
    with col2:
        gen_flashcards = st.checkbox("Flashcards", value=True, help="Study flashcards")
    with col3:
        gen_quiz = st.checkbox("Quiz", value=True, help="Practice quiz")

    if not (gen_lecture or gen_flashcards or gen_quiz):
        st.warning("Select at least one content type to generate")
    else:
        st.divider()

        if st.button("Generate", use_container_width=True, type="primary", icon=":material/auto_awesome:"):
            # Store generation data in session state
            st.session_state.generation_data = {
                'content': content_text,
                'filename': filename,
                'gen_lecture': gen_lecture,
                'gen_flashcards': gen_flashcards,
                'gen_quiz': gen_quiz
            }
            # Set flag to trigger generation at top of page
            st.session_state.is_generating = True
            st.rerun()
