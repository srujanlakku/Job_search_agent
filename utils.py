import re
import json
import pandas as pd
import streamlit as st
import os
from datetime import datetime

def clean_text(text: str) -> str:
    """Remove excessive whitespace while keeping useful technical symbols."""
    # Replace multiple whitespaces/newlines with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def truncate_text(text: str, max_chars: int = 15000) -> str:
    """Safely trim long resume text for Gemini prompt."""
    if len(text) > max_chars:
        return text[:max_chars] + "... [truncated]"
    return text

def extract_json_from_text(text: str):
    """
    Parse JSON from text, supporting markdown blocks and extra text.
    Returns Python dict/list or None.
    """
    if not text:
        return None
    
    # Try to find JSON block in markdown
    match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
    if match:
        json_str = match.group(1)
    else:
        # Try to find something that looks like JSON [ ... ] or { ... }
        match = re.search(r'(\[.*\]|\{.*\})', text, re.DOTALL)
        if match:
            json_str = match.group(1)
        else:
            json_str = text

    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return None

def safe_json_loads(text: str):
    """Wrapper around extract_json_from_text."""
    return extract_json_from_text(text)

def deduplicate_jobs(jobs: list) -> list:
    """Remove duplicates using normalized job_title + company_name + apply_link."""
    seen = set()
    unique_jobs = []
    
    for job in jobs:
        # If it's a Pydantic model, convert to dict for processing
        job_data = job.model_dump() if hasattr(job, 'model_dump') else job
        
        title = str(job_data.get('job_title', '')).lower().strip()
        company = str(job_data.get('company_name', '')).lower().strip()
        link = str(job_data.get('apply_link', '')).lower().strip()
        portal = str(job_data.get('portal', '')).lower().strip()
        
        if link:
            key = f"{title}|{company}|{link}"
        else:
            key = f"{title}|{company}|{portal}"
            
        if key not in seen:
            seen.add(key)
            unique_jobs.append(job)
            
    return unique_jobs

def jobs_to_dataframe(jobs: list):
    """Convert Pydantic models or dict jobs into pandas DataFrame."""
    if not jobs:
        return pd.DataFrame()
        
    flat_jobs = []
    for job in jobs:
        job_dict = job.model_dump() if hasattr(job, 'model_dump') else job
        # Ensure matched_keywords becomes comma-separated string
        if isinstance(job_dict.get('matched_keywords'), list):
            job_dict['matched_keywords'] = ", ".join(job_dict['matched_keywords'])
        flat_jobs.append(job_dict)
        
    return pd.DataFrame(flat_jobs)

def make_keywords_string(keyword_data) -> str:
    """Combine various keyword fields into a single string."""
    fields = [
        'top_search_keywords', 
        'technical_skills', 
        'programming_languages', 
        'frameworks', 
        'databases', 
        'cloud_platforms', 
        'tools'
    ]
    
    all_keywords = []
    data_dict = keyword_data.model_dump() if hasattr(keyword_data, 'model_dump') else keyword_data
    
    for field in fields:
        val = data_dict.get(field, [])
        if isinstance(val, list):
            all_keywords.extend(val)
            
    return ", ".join(list(set(all_keywords)))

def safe_get_secret(key: str, default=None):
    """Try st.secrets first, then env variables."""
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.getenv(key, default)

def get_current_48_hour_context() -> str:
    """Return context string for 48-hour job search."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return (
        f"The current local time is {now}. "
        "IMPORTANT: Only return job openings that were posted within the last 48 hours from this time. "
        "If a job portal doesn't show a clear timestamp, only include it if there is strong evidence "
        "it was posted extremely recently (e.g., '1 day ago', 'just now')."
    )
