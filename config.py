"""
Configuration management for Smart Lecture Notes
Handles environment variables and application settings
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration"""

    # MongoDB Settings
    MONGODB_URI = os.getenv('MONGODB_URI', '')
    MONGODB_DATABASE = os.getenv('MONGODB_DATABASE', 'smart_lecture_notes')

    # OpenAI Settings
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')

    # Application Settings
    USE_MOCK_DATA = os.getenv('USE_MOCK_DATA', 'False').lower() == 'true'

    @classmethod
    def is_mongodb_configured(cls):
        """Check if MongoDB is properly configured"""
        is_configured = bool(cls.MONGODB_URI and cls.MONGODB_URI.startswith('mongodb'))

        # Debug logging
        if not cls.MONGODB_URI:
            print("[X] MongoDB URI is empty")
        elif not cls.MONGODB_URI.startswith('mongodb'):
            print(f"[X] MongoDB URI doesn't start with 'mongodb': {cls.MONGODB_URI[:20]}...")
        else:
            print(f"[OK] MongoDB URI found: {cls.MONGODB_URI[:30]}...")

        return is_configured

    @classmethod
    def is_openai_configured(cls):
        """Check if OpenAI is properly configured"""
        is_configured = bool(cls.OPENAI_API_KEY and cls.OPENAI_API_KEY.startswith('sk-'))

        # Debug logging
        if not cls.OPENAI_API_KEY:
            print("[X] OpenAI API key is empty")
        elif not cls.OPENAI_API_KEY.startswith('sk-'):
            print(f"[X] OpenAI API key doesn't start with 'sk-': {cls.OPENAI_API_KEY[:10]}...")
        else:
            print(f"[OK] OpenAI API key found: {cls.OPENAI_API_KEY[:15]}...")

        return is_configured

    @classmethod
    def get_status(cls):
        """Get configuration status"""
        mongodb_ok = cls.is_mongodb_configured()
        openai_ok = cls.is_openai_configured()

        print("\n=== Configuration Status ===")
        print(f"USE_MOCK_DATA setting: {cls.USE_MOCK_DATA}")
        print(f"MongoDB configured: {mongodb_ok}")
        print(f"OpenAI configured: {openai_ok}")
        print(f"Will use mock data: {cls.USE_MOCK_DATA or not mongodb_ok}")
        print("===========================\n")

        return {
            'mongodb': mongodb_ok,
            'openai': openai_ok,
            'using_mock': cls.USE_MOCK_DATA or not mongodb_ok
        }

# Create config instance
config = Config()
