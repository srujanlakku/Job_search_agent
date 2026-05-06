def calculate_match_score(job, keyword_data, location="", remote_only=False) -> int:
    """Calculate a match score from 0 to 100 based on job and user profile."""
    score = 0
    
    # Handle dict or Pydantic model
    job_dict = job if isinstance(job, dict) else (job.model_dump() if hasattr(job, 'model_dump') else {})
    kw_dict = keyword_data if isinstance(keyword_data, dict) else (keyword_data.model_dump() if hasattr(keyword_data, 'model_dump') else {})
    
    if not job_dict or not kw_dict:
        return 0

    # 1. Matched Keywords (Up to 50 points)
    matched_kws = job_dict.get('matched_keywords', [])
    if isinstance(matched_kws, str):
        matched_kws = [k.strip() for k in matched_kws.split(',')]
        
    top_kws = kw_dict.get('top_search_keywords', [])
    all_kws = top_kws + kw_dict.get('technical_skills', []) + kw_dict.get('programming_languages', [])
    
    if all_kws and matched_kws:
        # Calculate ratio of matched keywords to expected baseline (e.g. 5 matches = max points)
        ratio = min(len(matched_kws) / 5.0, 1.0)
        score += int(50 * ratio)
        
    # 2. Job Title Relevance (Up to 25 points)
    job_title = str(job_dict.get('job_title', '')).lower()
    possible_titles = [str(t).lower() for t in kw_dict.get('possible_job_titles', [])]
    
    if any(title in job_title for title in possible_titles):
        score += 25
    elif job_title:
        # Partial match
        score += 10
        
    # 3. Location / Remote Preference (Up to 15 points)
    job_location = str(job_dict.get('location', '')).lower()
    target_location = str(location).lower()
    
    if remote_only and 'remote' in job_location:
        score += 15
    elif target_location and target_location in job_location:
        score += 15
    elif not remote_only and not target_location:
        score += 15 # Default points if user has no strict preference
    elif 'remote' in job_location:
        score += 10 # Remote is usually universally okay
        
    # 4. AI Confidence (Up to 10 points)
    confidence = str(job_dict.get('confidence', '')).lower()
    if confidence == 'high':
        score += 10
    elif confidence == 'medium':
        score += 5
        
    # Cap at 100
    return min(100, score)

def add_match_scores(jobs, keyword_data, location="", remote_only=False):
    """Add match_score to each job and sort descending."""
    for job in jobs:
        score = calculate_match_score(job, keyword_data, location, remote_only)
        if isinstance(job, dict):
            job['match_score'] = score
        elif hasattr(job, 'match_score'):
            job.match_score = score
            
    # Sort
    if jobs and hasattr(jobs[0], 'match_score'):
        jobs.sort(key=lambda x: x.match_score, reverse=True)
    elif jobs and isinstance(jobs[0], dict):
        jobs.sort(key=lambda x: x.get('match_score', 0), reverse=True)
        
    return jobs
