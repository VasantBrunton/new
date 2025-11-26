"""
Database service with MongoDB integration and mock fallback
Includes secure password hashing with bcrypt
"""

from config import config
import streamlit as st
import bcrypt


class DatabaseService:
    """Database service with MongoDB or mock storage"""

    def __init__(self):
        print("\n=== Database Service Initialization ===")

        # Check if we should use mock data
        if config.USE_MOCK_DATA:
            print("[!] USE_MOCK_DATA is True - forcing mock mode")
            self.use_mock = True
            self._init_mock_storage()
            return

        if not config.is_mongodb_configured():
            print("[!] MongoDB not configured - using mock mode")
            self.use_mock = True
            self._init_mock_storage()
            return

        # Try to connect to MongoDB
        print(f"Attempting to connect to MongoDB...")
        print(f"Database: {config.MONGODB_DATABASE}")

        try:
            from pymongo import MongoClient
            from pymongo.errors import ConnectionFailure, ConfigurationError

            self.client = MongoClient(
                config.MONGODB_URI,
                serverSelectionTimeoutMS=5000  # 5 second timeout
            )
            self.db = self.client[config.MONGODB_DATABASE]

            # Test connection
            print("Testing connection...")
            self.client.server_info()

            print("[OK] MongoDB connected successfully!")
            print(f"     Database: {config.MONGODB_DATABASE}")
            self.use_mock = False

        except ConnectionFailure as e:
            print(f"[X] MongoDB connection failed: {str(e)}")
            st.warning(f"MongoDB connection failed: {str(e)}. Using mock data.")
            self.use_mock = True
            self._init_mock_storage()

        except ConfigurationError as e:
            print(f"[X] MongoDB configuration error: {str(e)}")
            st.warning(f"MongoDB configuration error: {str(e)}. Using mock data.")
            self.use_mock = True
            self._init_mock_storage()

        except Exception as e:
            print(f"[X] Unexpected error connecting to MongoDB: {str(e)}")
            st.warning(f"Database error: {str(e)}. Using mock data.")
            self.use_mock = True
            self._init_mock_storage()

        print("======================================\n")

    def _init_mock_storage(self):
        """Initialize mock storage in session state with hashed demo password"""
        if 'mock_users' not in st.session_state:
            # Create demo user with hashed password
            demo_password_hash = bcrypt.hashpw('demo123'.encode('utf-8'), bcrypt.gensalt())
            st.session_state.mock_users = {
                'demo': {
                    'password': demo_password_hash,
                    'id': 1,
                    'email': 'demo@example.com'
                }
            }

        if 'mock_uploads' not in st.session_state:
            st.session_state.mock_uploads = []

        if 'mock_lectures' not in st.session_state:
            st.session_state.mock_lectures = {
                1: {
                    'title': 'Introduction to Python - Demo',
                    'content': '# Introduction to Python\n\nPython is a high-level programming language...',
                    'user_id': 1
                }
            }

        if 'mock_flashcards' not in st.session_state:
            st.session_state.mock_flashcards = {
                1: {
                    'title': 'Introduction to Python - Demo',
                    'cards': [
                        {'question': 'What is Python?', 'answer': 'A high-level programming language'},
                        {'question': 'What is a variable?', 'answer': 'A container for storing data'}
                    ],
                    'user_id': 1
                }
            }

        if 'mock_quizzes' not in st.session_state:
            st.session_state.mock_quizzes = {
                1: {
                    'title': 'Introduction to Python - Demo',
                    'questions': [
                        {
                            'question': 'What is Python?',
                            'options': ['A snake', 'A programming language', 'A game', 'A framework'],
                            'correct': 1
                        }
                    ],
                    'user_id': 1
                }
            }

        # Add demo upload if none exists for demo user
        if not any(u.get('user_id') == 1 for u in st.session_state.mock_uploads):
            st.session_state.mock_uploads.append({
                'id': 1,
                'user_id': 1,
                'filename': 'Introduction to Python - Demo',
                'date': '2025-11-09 12:00',
                'lecture_id': 1,
                'flashcard_id': 1,
                'quiz_id': 1
            })

    @staticmethod
    def hash_password(password):
        """Hash a password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    @staticmethod
    def verify_password(password, hashed_password):
        """Verify a password against its hash"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed_password)
        except Exception:
            return False

    # User operations
    def get_user(self, username):
        """Get user by username"""
        if self.use_mock:
            return st.session_state.mock_users.get(username)
        else:
            return self.db.users.find_one({'username': username})

    def create_user(self, username, password, email):
        """Create new user with hashed password"""
        # Hash the password before storing
        hashed_password = self.hash_password(password)

        if self.use_mock:
            new_id = max([u['id'] for u in st.session_state.mock_users.values()], default=0) + 1
            st.session_state.mock_users[username] = {
                'password': hashed_password,
                'id': new_id,
                'email': email
            }
            return new_id
        else:
            # MongoDB auto-generates _id
            result = self.db.users.insert_one({
                'username': username,
                'password': hashed_password,
                'email': email
            })
            return result.inserted_id

    def authenticate_user(self, username, password):
        """
        Authenticate user by username and password
        Returns user data if successful, None if failed
        """
        user = self.get_user(username)

        if not user:
            return None

        # Verify password against hash
        if self.verify_password(password, user['password']):
            # Return user without password
            # Mock uses 'id', MongoDB uses '_id'
            user_id = user.get('id') if self.use_mock else user['_id']

            return {
                'id': user_id,
                'username': username,
                'email': user.get('email', '')
            }

        return None

    # Upload operations
    def create_upload(self, upload_data):
        """Create new upload record"""
        if self.use_mock:
            upload_id = len(st.session_state.mock_uploads) + 1
            upload_data['id'] = upload_id
            st.session_state.mock_uploads.append(upload_data)
            print(f"[MOCK] Created upload with id={upload_id}, filename={upload_data.get('filename')}")
            print(f"[MOCK] Total uploads now: {len(st.session_state.mock_uploads)}")
            return upload_id
        else:
            print(f"[MONGODB] Creating upload: {upload_data.get('filename')}")
            result = self.db.uploads.insert_one(upload_data)
            print(f"[MONGODB] Created upload with _id={result.inserted_id}")
            return result.inserted_id

    def get_user_uploads(self, user_id):
        """Get all uploads for a user"""
        if self.use_mock:
            print(f"[MOCK] Querying uploads for user_id: {user_id}")
            uploads = [u for u in st.session_state.mock_uploads if u['user_id'] == user_id]
            print(f"[MOCK] Found {len(uploads)} uploads in session state")
            print(f"[MOCK] Total mock_uploads: {len(st.session_state.mock_uploads)}")
            return uploads
        else:
            print(f"[MONGODB] Querying uploads for user_id: {user_id} (type: {type(user_id)})")
            uploads = list(self.db.uploads.find({'user_id': user_id}))
            print(f"[MONGODB] Found {len(uploads)} uploads")
            return uploads

    def delete_upload(self, upload_id):
        """Delete an upload and all related content (lecture, flashcards, quiz)"""
        if self.use_mock:
            # Find the upload to get related IDs
            upload = next((u for u in st.session_state.mock_uploads if u['id'] == upload_id), None)

            if upload:
                # Delete related content
                if upload.get('lecture_id'):
                    st.session_state.mock_lectures.pop(upload['lecture_id'], None)
                    print(f"[MOCK] Deleted lecture {upload['lecture_id']}")

                if upload.get('flashcard_id'):
                    st.session_state.mock_flashcards.pop(upload['flashcard_id'], None)
                    print(f"[MOCK] Deleted flashcards {upload['flashcard_id']}")

                if upload.get('quiz_id'):
                    st.session_state.mock_quizzes.pop(upload['quiz_id'], None)
                    print(f"[MOCK] Deleted quiz {upload['quiz_id']}")

                # Delete the upload itself
                st.session_state.mock_uploads = [u for u in st.session_state.mock_uploads if u['id'] != upload_id]
                print(f"[MOCK] Deleted upload {upload_id}")
        else:
            # Find the upload to get related IDs
            upload = self.db.uploads.find_one({'_id': upload_id})

            if upload:
                # Delete related content
                if upload.get('lecture_id'):
                    self.db.lectures.delete_one({'_id': upload['lecture_id']})
                    print(f"[MONGODB] Deleted lecture {upload['lecture_id']}")

                if upload.get('flashcard_id'):
                    self.db.flashcards.delete_one({'_id': upload['flashcard_id']})
                    print(f"[MONGODB] Deleted flashcards {upload['flashcard_id']}")

                if upload.get('quiz_id'):
                    self.db.quizzes.delete_one({'_id': upload['quiz_id']})
                    print(f"[MONGODB] Deleted quiz {upload['quiz_id']}")

                # Delete the upload itself
                self.db.uploads.delete_one({'_id': upload_id})
                print(f"[MONGODB] Deleted upload {upload_id}")

    # Content operations
    def save_lecture(self, lecture_data):
        """Save lecture content"""
        if self.use_mock:
            lecture_id = len(st.session_state.mock_lectures) + 1
            st.session_state.mock_lectures[lecture_id] = lecture_data
            return lecture_id
        else:
            result = self.db.lectures.insert_one(lecture_data)
            return result.inserted_id

    def get_lecture(self, lecture_id):
        """Get lecture by ID"""
        if self.use_mock:
            return st.session_state.mock_lectures.get(lecture_id)
        else:
            return self.db.lectures.find_one({'_id': lecture_id})

    def save_flashcards(self, flashcard_data):
        """Save flashcard set"""
        if self.use_mock:
            flashcard_id = len(st.session_state.mock_flashcards) + 1
            st.session_state.mock_flashcards[flashcard_id] = flashcard_data
            return flashcard_id
        else:
            result = self.db.flashcards.insert_one(flashcard_data)
            return result.inserted_id

    def get_flashcards(self, flashcard_id):
        """Get flashcard set by ID"""
        if self.use_mock:
            return st.session_state.mock_flashcards.get(flashcard_id)
        else:
            return self.db.flashcards.find_one({'_id': flashcard_id})

    def save_quiz(self, quiz_data):
        """Save quiz"""
        if self.use_mock:
            quiz_id = len(st.session_state.mock_quizzes) + 1
            st.session_state.mock_quizzes[quiz_id] = quiz_data
            return quiz_id
        else:
            result = self.db.quizzes.insert_one(quiz_data)
            return result.inserted_id

    def get_quiz(self, quiz_id):
        """Get quiz by ID"""
        if self.use_mock:
            return st.session_state.mock_quizzes.get(quiz_id)
        else:
            return self.db.quizzes.find_one({'_id': quiz_id})


# Create database service instance
db = DatabaseService()
