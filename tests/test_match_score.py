import sys
import os

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from match_score import calculate_match_score

def test_match_score():
    # Setup mock data
    keyword_data = {
        "top_search_keywords": ["python", "django", "sql"],
        "technical_skills": ["git", "docker"],
        "programming_languages": ["python", "javascript"],
        "possible_job_titles": ["backend developer", "python developer"]
    }
    
    perfect_job = {
        "job_title": "Senior Backend Developer",
        "matched_keywords": ["python", "django", "sql", "git", "docker"],
        "location": "remote",
        "confidence": "high"
    }
    
    poor_job = {
        "job_title": "Frontend Engineer",
        "matched_keywords": ["javascript"],
        "location": "new york",
        "confidence": "low"
    }
    
    score1 = calculate_match_score(perfect_job, keyword_data, location="", remote_only=True)
    score2 = calculate_match_score(poor_job, keyword_data, location="boston", remote_only=False)
    
    assert isinstance(score1, int)
    assert 0 <= score1 <= 100
    assert 0 <= score2 <= 100
    assert score1 > score2  # Perfect job should score much higher
    
    print("Match score tests passed!")

if __name__ == "__main__":
    test_match_score()
