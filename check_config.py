"""
Quick script to check your configuration
Run this to debug .env issues
"""

import os
from dotenv import load_dotenv

print("\n" + "="*50)
print("Configuration Check")
print("="*50)

# Check if .env file exists
env_path = ".env"
if os.path.exists(env_path):
    print(f"[OK] .env file found at: {os.path.abspath(env_path)}")
else:
    print(f"[X] .env file NOT found at: {os.path.abspath(env_path)}")
    print("    Create a .env file in the project root")
    exit(1)

# Load .env
load_dotenv()
print("[OK] .env file loaded")

# Check each variable
print("\n" + "-"*50)
print("Environment Variables:")
print("-"*50)

mongodb_uri = os.getenv('MONGODB_URI', '')
mongodb_db = os.getenv('MONGODB_DATABASE', 'smart_lecture_notes')
openai_key = os.getenv('OPENAI_API_KEY', '')
use_mock = os.getenv('USE_MOCK_DATA', 'False')

# MongoDB URI
if mongodb_uri:
    # Mask password for security
    if '@' in mongodb_uri:
        parts = mongodb_uri.split('@')
        masked = parts[0][:30] + '***@' + parts[1]
    else:
        masked = mongodb_uri[:30] + '...'
    print(f"MONGODB_URI: {masked}")

    if mongodb_uri.startswith('mongodb://') or mongodb_uri.startswith('mongodb+srv://'):
        print("  [OK] Valid MongoDB URI format")
    else:
        print("  [X] Invalid MongoDB URI format")
        print("      Should start with 'mongodb://' or 'mongodb+srv://'")
else:
    print("MONGODB_URI: [X] NOT SET")

# MongoDB Database
print(f"MONGODB_DATABASE: {mongodb_db}")

# OpenAI Key
if openai_key:
    print(f"OPENAI_API_KEY: {openai_key[:15]}...")
    if openai_key.startswith('sk-'):
        print("  [OK] Valid OpenAI key format")
    else:
        print("  [X] Invalid OpenAI key format")
        print("      Should start with 'sk-'")
else:
    print("OPENAI_API_KEY: [X] NOT SET")

# OpenAI Model
openai_model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
print(f"OPENAI_MODEL: {openai_model}")
if openai_model in ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo', 'gpt-4o', 'gpt-4o-mini']:
    print("  [OK] Valid model")
else:
    print(f"  [!] Non-standard model (may still work)")

# Use Mock Data
print(f"USE_MOCK_DATA: {use_mock}")
if use_mock.lower() == 'true':
    print("  [!] Mock data is FORCED - set to 'False' to use MongoDB")

print("\n" + "="*50)
print("Configuration Summary")
print("="*50)

if mongodb_uri and mongodb_uri.startswith('mongodb'):
    print("[OK] MongoDB: Ready to connect")
else:
    print("[X] MongoDB: Not configured")

if openai_key and openai_key.startswith('sk-'):
    print("[OK] OpenAI: Configured")
else:
    print("[X] OpenAI: Not configured")

if use_mock.lower() == 'true':
    print("[!] Mock Mode: ENABLED")
    print("    Set USE_MOCK_DATA=False in .env to use real services")
else:
    print("[OK] Mock Mode: Disabled")

print("="*50 + "\n")

# Test MongoDB connection if configured
if mongodb_uri and mongodb_uri.startswith('mongodb') and use_mock.lower() != 'true':
    print("Testing MongoDB connection...")
    try:
        from pymongo import MongoClient
        client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000)
        client.server_info()
        print("[OK] MongoDB connection successful!")

        db = client[mongodb_db]
        print(f"     Database: {mongodb_db}")
        print(f"     Collections: {db.list_collection_names() or 'None yet (will be created on first use)'}")

    except Exception as e:
        print(f"[X] MongoDB connection failed: {str(e)}")
        print("\nPossible issues:")
        print("  - Check your MongoDB Atlas IP whitelist")
        print("  - Verify username/password are correct")
        print("  - Ensure cluster is running")

# Test OpenAI connection if configured
if openai_key and openai_key.startswith('sk-') and use_mock.lower() != 'true':
    print("Testing OpenAI connection...")
    try:
        # Check OpenAI library version first
        import openai
        print(f"     OpenAI library version: {openai.__version__}")

        # Check if version is compatible (should be 1.0.0+)
        version_parts = openai.__version__.split('.')
        major_version = int(version_parts[0])

        if major_version < 1:
            print(f"[X] OpenAI library version {openai.__version__} is outdated")
            print("    Please upgrade: pip install --upgrade openai")
            print("    Required version: 1.0.0 or higher")
        else:
            # Test connection with new API (v1.0+)
            from openai import OpenAI

            # Check for proxy environment variables that might cause issues
            import os
            proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']
            active_proxies = {var: os.getenv(var) for var in proxy_vars if os.getenv(var)}
            if active_proxies:
                print(f"     [!] Proxy environment variables detected: {list(active_proxies.keys())}")

            # Initialize client with explicit parameters
            client = OpenAI(
                api_key=openai_key,
                timeout=30.0
            )

            # Simple test - list models
            models = client.models.list()
            print("[OK] OpenAI connection successful!")
            print(f"     Model to use: {openai_model}")
            print(f"     API is responding correctly")

    except ImportError:
        print("[X] OpenAI library not installed")
        print("    Run: pip install -r requirements.txt")
    except Exception as e:
        print(f"[X] OpenAI connection failed: {str(e)}")
        print("\nPossible issues:")
        print("  - Invalid API key")
        print("  - API key doesn't have required permissions")
        print("  - Network/firewall blocking OpenAI API")
        print("  - Outdated OpenAI library (run: pip install --upgrade openai)")

print("\n")
