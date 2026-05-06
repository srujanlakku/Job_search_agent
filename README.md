# Gemini Resume Job Search Bot

A powerful AI-driven tool that analyzes your resume using Google Gemini and finds matching job openings posted within the last 48 hours across multiple job portals.

## 🚀 Features
- **Resume Parsing**: Extracts text from PDF, DOCX, and TXT files.
- **AI Analysis**: Uses Gemini to extract technical keywords, skills, and suitable job titles.
- **Real-time Job Search**: Utilizes Gemini Google Search grounding to find recent job postings.
- **Portals**: Searches across LinkedIn, Naukri, Indeed, Glassdoor, and 8+ other platforms.
- **Freshness Guarantee**: Filters for jobs posted only within the last 48 hours.
- **Detailed Insights**: Provides reason for match, confidence score, and direct apply links.
- **Export**: Download search results as CSV or JSON.

## 🛠️ Tech Stack
- **Python 3.10+**
- **Streamlit**: Web Interface
- **google-genai**: Official Google Gemini SDK
- **PyMuPDF / python-docx**: Document parsing
- **Pandas**: Data handling
- **Pydantic**: Data validation
- **Tenacity**: Robust API retry handling

## 📂 Folder Structure
```
gemini-resume-job-search-bot/
├── app.py              # Main Streamlit app
├── config.py           # Configuration & API key management
├── resume_parser.py    # Document text extraction logic
├── gemini_service.py   # Gemini API & Grounding search logic
├── schemas.py          # Pydantic data models
├── utils.py            # Helper functions
├── job_portals.py      # List of supported job portals
├── requirements.txt    # Project dependencies
├── .env.example        # Template for environment variables
├── .gitignore          # Files to exclude from Git
├── README.md           # Project documentation
├── DEPLOYMENT.md       # Deployment instructions
├── sample_resume.txt   # Test resume file
└── tests/              # Test suite
```

## ⚙️ Local Setup

1. **Clone the repository**:
   ```bash
   git clone <repo-url>
   cd gemini-resume-job-search-bot
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the environment**:
   - Windows: `.venv\Scripts\activate`
   - Mac/Linux: `source .venv/bin/activate`

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up API Key**:
   - Create a `.env` file from `.env.example`.
   - Add your `GEMINI_API_KEY`.

6. **Run the app**:
   ```bash
   streamlit run app.py
   ```

## 🌐 Deployment to Streamlit Cloud

1. Push your code to a GitHub repository.
2. Log in to [Streamlit Community Cloud](https://share.streamlit.io/).
3. Click "New app" and select your repository.
4. In "Advanced settings", add your secrets:
   ```toml
   GEMINI_API_KEY = "your_api_key_here"
   GEMINI_MODEL = "gemini-2.0-flash"
   ```
5. Click "Deploy".

## ⚠️ Limitations
- **Grounding Latency**: Searching the web with Gemini Grounding can take 30-60 seconds.
- **Anti-Scraping**: Some portals may occasionally block automated search discovery.
- **Timestamp Accuracy**: If a portal doesn't show a clear "posted X hours ago", the bot relies on Gemini's best judgment of recency.
- **Hallucination Prevention**: The bot is instructed to never invent jobs or links. If results are scarce, it will return an empty list rather than fake data.

## 🤝 Contributing
Feel free to open issues or submit pull requests for improvements!
