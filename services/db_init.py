"""
MongoDB initialization and indexing
No migrations needed for MongoDB (NoSQL), but we set up indexes for performance
"""

import sys
import os

# Add parent directory to path so we can import config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import config


def initialize_database():
    """
    Initialize MongoDB with proper indexes
    Only runs if MongoDB is configured
    """
    if not config.is_mongodb_configured():
        print("❌ MongoDB not configured in .env file")
        print("   Set MONGODB_URI in .env to initialize database")
        return False

    try:
        from pymongo import MongoClient, ASCENDING, DESCENDING

        print("Connecting to MongoDB...")
        client = MongoClient(config.MONGODB_URI)
        db = client[config.MONGODB_DATABASE]

        # Test connection
        client.server_info()
        print(f"✓ Connected to database: {config.MONGODB_DATABASE}")

        # Create indexes for better query performance

        print("\nCreating indexes...")

        # Users collection - unique username and email
        db.users.create_index([("username", ASCENDING)], unique=True)
        print("  ✓ users.username (unique)")

        db.users.create_index([("email", ASCENDING)], unique=True)
        print("  ✓ users.email (unique)")

        # Uploads collection - index by user_id and date
        db.uploads.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
        print("  ✓ uploads.user_id + created_at")

        # Lectures collection - index by user_id
        db.lectures.create_index([("user_id", ASCENDING)])
        print("  ✓ lectures.user_id")

        # Flashcards collection - index by user_id
        db.flashcards.create_index([("user_id", ASCENDING)])
        print("  ✓ flashcards.user_id")

        # Quizzes collection - index by user_id
        db.quizzes.create_index([("user_id", ASCENDING)])
        print("  ✓ quizzes.user_id")

        print("\n✓ Database initialized successfully!")
        print(f"   Database: {config.MONGODB_DATABASE}")
        print(f"   Collections ready: users, uploads, lectures, flashcards, quizzes")

        return True

    except Exception as e:
        print(f"\n❌ Database initialization failed: {str(e)}")
        return False


if __name__ == "__main__":
    initialize_database()
