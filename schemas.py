from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class ResumeKeywordAnalysis(BaseModel):
    candidate_summary: str
    experience_level: str
    possible_job_titles: List[str] = Field(default_factory=list)
    technical_skills: List[str] = Field(default_factory=list)
    programming_languages: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    databases: List[str] = Field(default_factory=list)
    cloud_platforms: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    top_search_keywords: List[str] = Field(default_factory=list)
    resume_strengths: List[str] = Field(default_factory=list)
    missing_keywords: List[str] = Field(default_factory=list)
    ats_improvement_suggestions: List[str] = Field(default_factory=list)

class JobResult(BaseModel):
    job_title: str
    company_name: str
    portal: str
    location: str
    posted_time: str
    job_description_summary: str
    matched_keywords: List[str] = Field(default_factory=list)
    apply_link: str
    confidence: str
    reason_for_match: str

class JobSearchResponse(BaseModel):
    search_summary: Dict
    jobs: List[JobResult] = Field(default_factory=list)
