# Smart Lecture Notes

An AI-powered study companion that transforms lecture materials into interactive summaries, flashcards, and quizzes using OpenAI and MongoDB.

## Features

- **Smart Upload System** - Upload PDFs, DOCX, TXT files or paste text directly
- **PDF Text Extraction** - Automatic text extraction from PDF documents
- **AI-Powered Generation** - Automatic lecture summaries, flashcards, and quizzes via OpenAI
- **Interactive Learning** - Flip-based flashcard viewer and quiz system with scoring
- **User Management** - Secure bcrypt password hashing and authentication
- **Cloud Storage** - MongoDB Atlas integration for persistent storage
- **Fallback Mode** - Works with mock data when APIs aren't configured
- **Mobile-Friendly** - Clean, responsive dark theme UI
- **Cascade Delete** - Deleting uploads removes all related content (lectures, flashcards, quizzes)

## Requirements

- **Python 3.8+** (required)
- **MongoDB Atlas** (optional - has mock fallback)
- **OpenAI API key** (optional - has mock fallback)

## Quick Start

### 1. Clone Repository

```bash
git clone <repository-url>
cd stupefied-darkness
```

### 2. Create Virtual Environment

**Linux/macOS/WSL:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Installed packages:**
- `streamlit==1.40.1` - Web framework
- `python-dotenv==1.0.0` - Environment variable management
- `pymongo==4.6.1` - MongoDB driver
- `openai==1.12.0` - OpenAI API client
- `PyPDF2==3.0.1` - PDF text extraction
- `python-docx==1.1.0` - DOCX file support
- `bcrypt==4.1.2` - Secure password hashing

### 4. Run Application (Mock Mode)

**No configuration needed!** Run immediately with demo data:

```bash
streamlit run main.py
```

The app opens at `http://localhost:8501`

**Demo credentials:**
- Username: `demo`
- Password: `demo123`

The sidebar will show "**Mock Mode Active**" - data resets on restart.

### 5. Production Setup (Optional)

For persistent storage and real AI generation, configure your services:

#### Step 1: Create `.env` File

Copy the example:
```bash
cp .env.example .env
```

Or create manually:
```env
# MongoDB Configuration (optional)
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DATABASE=smart_lecture_notes

# OpenAI Configuration (optional)
OPENAI_API_KEY=sk-your-key-here

# Force mock mode (set to True to disable all external services)
USE_MOCK_DATA=False
```

#### Step 2: Get MongoDB Credentials

1. Create free account at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register)
2. Create a new cluster (free M0 tier available)
3. Go to **Database Access** → Create database user
4. Go to **Network Access** → Add IP Address (use `0.0.0.0/0` for development)
5. Go to **Database** → Connect → Choose "Connect your application"
6. Copy the connection string and replace `<username>`, `<password>`, `<dbname>`

Example:
```
mongodb+srv://myuser:mypassword@cluster0.abc123.mongodb.net/
```

#### Step 3: Get OpenAI API Key (Optional)

1. Create account at [OpenAI Platform](https://platform.openai.com/)
2. Go to **API Keys** → Create new key
3. Copy the key (starts with `sk-`)
4. Add to `.env` file

**Note:** Without OpenAI, app uses mock AI-generated content (still fully functional)

#### Step 4: Verify Configuration

Run the diagnostic script:
```bash
python check_config.py
```

Expected output:
```
✓ .env file found
✓ MongoDB URI found: mongodb+srv://...
✓ Valid MongoDB URI format
✓ OpenAI API key found: sk-...
✓ Valid OpenAI key format
✓ MongoDB connection successful!
```

#### Step 5: Run in Production Mode

```bash
streamlit run main.py
```

Sidebar will show "**Production Mode**" with service status.

| **Full Production** | ✓ | ✓ | Persistent | Real AI |

**Force Mock Mode:**
Set `USE_MOCK_DATA=True` in `.env` to disable all external services.

## Testing

### Manual Testing

1. **Start the app:**
   ```bash
   streamlit run main.py
   ```

2. **Test Mock Mode:**
   - Login with `demo` / `demo123`
   - Should see 1 demo upload on Dashboard
   - Click through: View Lecture → View Flashcards → Take Quiz
   - Try uploading new content (paste text method works in all modes)
   - Test delete functionality

3. **Test Registration:**
   - Click "Create Account"
   - Register a new user
   - Login with new credentials
   - Upload should be empty (new user)

4. **Test Upload Flow:**
   - Go to "Upload" page
   - Either upload a PDF/TXT/DOCX file OR paste text
   - Select what to generate (lecture, flashcards, quiz)
   - Click "Generate"
   - Verify content appears in "My Uploads"
   - Click through generated content

5. **Test Database Persistence** (if MongoDB configured):
   - Upload some content
   - Restart the Streamlit app
   - Login - content should still be there

6. **Test Cascade Delete:**
   - Create an upload with lecture, flashcards, and quiz
   - Go to "My Uploads"
   - Click "Delete" on the upload
   - Verify it's removed from the list
   - Check database - related content should also be deleted

### Configuration Testing

**Test MongoDB Connection:**
```bash
python check_config.py
```

**Check Database Contents:**
```python
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()
client = MongoClient(os.getenv('MONGODB_URI'))
db = client[os.getenv('MONGODB_DATABASE', 'smart_lecture_notes')]

print("Users:", list(db.users.find()))
print("Uploads:", list(db.uploads.find()))
print("Lectures:", list(db.lectures.find()))
```

## Project Structure

```
stupefied-darkness/
├── main.py                 # Application entry point
├── config.py               # Environment configuration
├── check_config.py         # Configuration diagnostic tool
├── requirements.txt        # Python dependencies
├── stylesheet.css          # Custom CSS styling
├── .env                    # Environment variables (create this)
├── .env.example            # Environment template
├── .streamlit/
│   └── config.toml        # Streamlit configuration
├── services/
│   ├── database.py        # MongoDB + mock data service
│   ├── ai_service.py      # OpenAI + mock AI service
│   └── pdf_extractor.py   # PDF/DOCX text extraction
└── pages/
    ├── Login.py           # Login page
    ├── Register.py        # Registration page
    ├── Dashboard.py       # User dashboard
    ├── My_Uploads.py      # Upload management
    ├── Upload_New.py      # Upload interface
    ├── View_Lecture.py    # Lecture viewer
    ├── View_Flashcards.py # Flashcard study mode
    └── View_Quiz.py       # Interactive quiz
```

## Usage Guide

### Uploading Content

1. **Navigate to Upload page** (sidebar or Dashboard)
2. **Choose method:**
   - **Upload File:** PDF, TXT, or DOCX (max 50MB)
   - **Paste Text:** Directly paste lecture notes
3. **Select generation options:**
   - Lecture Summary (AI-generated overview)
   - Flashcards (Q&A study cards)
   - Quiz (Multiple choice questions)
4. **Click Generate** - wait for AI processing
5. **View or study** your generated content

### Studying with Flashcards

1. Click "Flashcards" on any upload
2. Use **Next/Previous** to navigate cards
3. Click **Show Answer** to flip the card
4. Use **Restart** to begin again

### Taking Quizzes

1. Click "Take Quiz" on any upload
2. Click **Start Quiz**
3. Select answers for all questions
4. Click **Submit Quiz**
5. Review your score and correct answers
6. Use **Retake Quiz** to try again

### Managing Uploads

- **Dashboard:** Quick overview of recent uploads
- **My Uploads:** Full list with management options
- **Delete:** Removes upload AND all related content (lectures, flashcards, quizzes)

## Troubleshooting

### MongoDB Connection Issues

**Problem:** "MongoDB connection failed" or stuck in Mock Mode

**Solutions:**
1. Run diagnostic: `python check_config.py`
2. Check MongoDB Atlas IP whitelist (add `0.0.0.0/0` for testing)
3. Verify username/password in connection string
4. Ensure cluster is running (not paused)
5. Check connection string format:
   ```
   mongodb+srv://username:password@cluster.mongodb.net/
   ```

### OpenAI API Issues

**Problem:** "OpenAI API error" or using mock AI content

**Solutions:**
1. Verify API key starts with `sk-`
2. Check OpenAI account has credits/billing enabled
3. Test key at [OpenAI Platform](https://platform.openai.com/)
4. App will fallback to mock content if API fails

### File Upload Issues

**Problem:** 403 error when uploading PDFs

**Solutions:**
1. Check file size (max 50MB)
2. Restart Streamlit app to reload config
3. Try the "Paste Text" method instead
4. Check terminal for specific error messages

### Login/Registration Issues

**Problem:** Can't login or register

**Solutions:**
1. For demo user: Use exact credentials `demo` / `demo123`
2. For new users: Ensure all fields filled, password ≥ 6 characters
3. Check terminal for error messages
4. If MongoDB: Verify database connection
5. If Mock: Restart app to reset session

### General Issues

**Check Python version:**
```bash
python --version  # Should be 3.8+
```

**Check installed packages:**
```bash
pip list | grep streamlit  # Should show 1.40.1
pip list | grep pymongo    # Should show 4.6.1
```

**View logs:**
Look at terminal where Streamlit is running for detailed error messages with `[MOCK]` or `[MONGODB]` prefixes.

**Clear cache:**
```bash
streamlit cache clear
```

**Fresh start:**
```bash
# Deactivate and reactivate virtual environment
deactivate
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt --upgrade
```

## Security Best Practices

### Password Security
- All passwords hashed with bcrypt
- No plain text password storage
- Works in both mock and production modes

### Environment Security
- **Never commit `.env` file** (already in `.gitignore`)
- Keep API keys secret and rotate regularly
- Use MongoDB IP whitelist in production
- Use environment variables for all credentials

## Development

### Running Locally
```bash
# Activate virtual environment
source .venv/bin/activate

# Run app
streamlit run main.py

# App runs on http://localhost:8501
```


### Debug Mode

Enable detailed logging by checking terminal output:
- `[MOCK]` prefix = Mock mode operations
- `[MONGODB]` prefix = Database operations
- Look for `=== Configuration Status ===` on startup


## Testing Connections

**Test Configuration:**
```bash
python check_config.py
```


