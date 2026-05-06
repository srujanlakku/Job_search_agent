# Deployment Guide

This guide explains how to deploy the **Gemini Resume Job Search Bot** locally and to the cloud.

## 💻 Local Deployment

1. **Prerequisites**:
   - Python 3.10 or higher.
   - A Google Gemini API Key from [Google AI Studio](https://aistudio.google.com/).

2. **Steps**:
   - Clone this repository.
   - Create a `.env` file:
     ```env
     GEMINI_API_KEY=your_key_here
     GEMINI_MODEL=gemini-2.0-flash
     ```
   - Install dependencies: `pip install -r requirements.txt`.
   - Start the server: `streamlit run app.py`.

## ☁️ Streamlit Community Cloud

1. **GitHub**:
   - Ensure your code is pushed to a public or private GitHub repository.
   - Do **NOT** commit your `.env` file.

2. **Streamlit Setup**:
   - Connect your GitHub account to Streamlit Cloud.
   - Select the repository, branch, and `app.py` as the main file.

3. **Secrets Management**:
   - Before deploying, go to **Advanced Settings** -> **Secrets**.
   - Paste the following:
     ```toml
     GEMINI_API_KEY = "your_actual_api_key"
     GEMINI_MODEL = "gemini-2.0-flash"
     ```

4. **Monitoring**:
   - Use the "Manage App" console to view logs if the app fails to start.

## 🛠️ Debugging Common Deployment Issues

- **Missing Dependency**: Ensure all libraries are in `requirements.txt`.
- **ModuleNotFoundError**: If you get errors about imports, ensure you are running `streamlit run app.py` from the root directory.
- **Invalid API Key**: Double-check your key in secrets or `.env`.
- **Quota Exceeded**: Gemini Flash has rate limits. If you see 429 errors, wait a minute or use a different key.
- **Grounding Failures**: If Google Search grounding is unavailable in your region, the job search may fail. Check Google's documentation for regional availability.
