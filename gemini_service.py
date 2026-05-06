from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential
import json
import streamlit as st

from schemas import ResumeKeywordAnalysis, JobSearchResponse, JobResult
from utils import extract_json_from_text, get_current_48_hour_context, deduplicate_jobs
from job_portals import format_portals_for_prompt

def get_gemini_client(api_key: str | None = None):
    """Initialize Gemini client."""
    if api_key:
        return genai.Client(api_key=api_key)
    
    # Try to find key in environment if not provided
    import os
    env_key = os.getenv("GEMINI_API_KEY")
    if env_key:
        return genai.Client(api_key=env_key)
        
    raise ValueError("GEMINI_API_KEY not found. Please provide it in the sidebar, .env, or secrets.")

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def call_gemini_json(prompt, api_key=None, model="gemini-2.0-flash", use_grounding=False, temperature=0.2):
    """Generic Gemini call with JSON parsing and retry logic."""
    client = get_gemini_client(api_key)
    
    if use_grounding:
        grounding_tool = types.Tool(google_search=types.GoogleSearch())
        config = types.GenerateContentConfig(
            tools=[grounding_tool],
            temperature=temperature
        )
    else:
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=temperature
        )
        
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=config
    )
    
    if not response or not response.text:
        return None
        
    parsed_json = extract_json_from_text(response.text)
    
    if parsed_json is None:
        # Retry once with repair prompt if initial parse fails
        repair_prompt = f"Convert the following text into valid JSON only. Ensure it matches the intended structure:\n\n{response.text}"
        repair_response = client.models.generate_content(
            model=model,
            contents=repair_prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        parsed_json = extract_json_from_text(repair_response.text)
        
    return parsed_json

def extract_resume_keywords_with_gemini(resume_text, api_key=None, model="gemini-2.0-flash"):
    """Analyze resume to extract keywords and search terms."""
    prompt = f"""
You are an expert technical recruiter and ATS resume analyzer.
Analyze this resume and extract only job-search-relevant information.
Return valid JSON only matching this schema:
{{
  "candidate_summary": "Short 2-3 sentence professional summary",
  "experience_level": "Entry, Mid, Senior, Lead, or Executive",
  "possible_job_titles": ["title1", "title2"],
  "technical_skills": [],
  "programming_languages": [],
  "frameworks": [],
  "databases": [],
  "cloud_platforms": [],
  "tools": [],
  "certifications": [],
  "top_search_keywords": [],
  "resume_strengths": [],
  "missing_keywords": [],
  "ats_improvement_suggestions": []
}}

Rules:
- top_search_keywords must contain 8 to 20 high-value search terms.
- Do not add skills not found or strongly implied in the resume.
- Return valid JSON only.

RESUME TEXT:
{resume_text}
"""
    
    data = call_gemini_json(prompt, api_key=api_key, model=model)
    if data:
        return ResumeKeywordAnalysis.model_validate(data)
    return None

def search_jobs_for_single_portal(portal, keyword_data, location="", remote_only=False, results_per_portal=3, api_key=None, model="gemini-2.5-flash"):
    """Search a single portal using Grounding."""
    time_context = get_current_48_hour_context()
    
    remote_instruction = "Focus ONLY on Remote job openings." if remote_only else ""
    location_instruction = f"Focus on jobs in: {location}." if location and not remote_only else ""
    
    prompt = f"""
You are a job search assistant. Use Google Search to find real, active job openings ON A SPECIFIC PORTAL.
{time_context}

User Requirements:
- Keywords: {keyword_data.top_search_keywords}
- Preferred Titles: {keyword_data.possible_job_titles}
- {location_instruction}
- {remote_instruction}

Search ONLY this portal: {portal}

Find up to {results_per_portal} high-quality matches.

Return valid JSON matching this schema:
{{
  "search_summary": {{
    "keywords_used": [],
    "job_titles_used": [],
    "portals_searched": ["{portal}"],
    "location": "{location}",
    "remote_only": {str(remote_only).lower()},
    "time_filter": "last 48 hours",
    "notes": "Any brief observations about the search"
  }},
  "jobs": [
    {{
      "job_title": "Full Job Title",
      "company_name": "Company Name",
      "portal": "{portal}",
      "location": "Job Location",
      "posted_time": "e.g. 12 hours ago, 1 day ago",
      "job_description_summary": "1-2 sentence summary of key requirements",
      "matched_keywords": ["keyword1", "keyword2"],
      "apply_link": "Direct URL to apply or view the job",
      "confidence": "high|medium|low",
      "reason_for_match": "Brief explanation why this fits the resume",
      "match_score": 0
    }}
  ]
}}

Rules:
- Return only REAL jobs found on the web.
- Return only jobs posted within last 48 hours.
- If exact posting time is not visible, skip unless strong recency evidence exists.
- Do not invent company names or apply links.
- If no jobs found, return jobs: [].
- Return JSON only.
"""
    data = call_gemini_json(prompt, api_key=api_key, model=model, use_grounding=True)
    if data:
        return data.get('jobs', [])
    return []

def search_recent_jobs_with_gemini(keyword_data, location="", remote_only=False, max_jobs=25, results_per_portal=2, api_key=None, model="gemini-2.5-flash"):
    """Search for recent jobs portal-by-portal and aggregate."""
    from job_portals import get_portal_names
    from match_score import add_match_scores
    
    portals = get_portal_names()
    all_jobs = []
    
    # Optional: We could run this in parallel, but for stability we run sequentially or limit portals
    # Let's search the first 10 portals
    search_portals = portals[:10]
    
    for portal in search_portals:
        try:
            jobs = search_jobs_for_single_portal(
                portal, keyword_data, location, remote_only, results_per_portal, api_key, model
            )
            all_jobs.extend(jobs)
            if len(all_jobs) >= max_jobs * 2: # Stop early if we have a lot
                break
        except Exception as e:
            print(f"Error searching {portal}: {e}")
            continue
            
    # Convert and deduplicate
    validated_jobs = [JobResult.model_validate(j) for j in all_jobs]
    unique_jobs = deduplicate_jobs(validated_jobs)
    
    # Add Match Scores
    scored_jobs = add_match_scores(unique_jobs, keyword_data, location, remote_only)
    
    final_jobs = scored_jobs[:max_jobs]
    
    summary = {
        "keywords_used": keyword_data.top_search_keywords,
        "portals_searched": search_portals,
        "location": location,
        "remote_only": remote_only,
        "time_filter": "last 48 hours",
        "notes": f"Aggregated {len(final_jobs)} jobs."
    }
    
    return JobSearchResponse(search_summary=summary, jobs=final_jobs)
