import os
from gemini_service import search_recent_jobs_with_gemini
from config import get_optional_secret

class BaseJobSearchProvider:
    """Base interface for search providers."""
    def search(self, keyword_data, location="", remote_only=False, max_jobs=25):
        raise NotImplementedError

class GeminiGroundedSearchProvider(BaseJobSearchProvider):
    """Default provider using Gemini Google Search Grounding."""
    def __init__(self, api_key=None, model=None, results_per_portal=2):
        self.api_key = api_key
        self.model = model
        self.results_per_portal = results_per_portal
        
    def search(self, keyword_data, location="", remote_only=False, max_jobs=25):
        return search_recent_jobs_with_gemini(
            keyword_data=keyword_data,
            location=location,
            remote_only=remote_only,
            max_jobs=max_jobs,
            results_per_portal=self.results_per_portal,
            api_key=self.api_key,
            model=self.model
        )

class OptionalAdzunaProvider(BaseJobSearchProvider):
    """Optional placeholder for Adzuna API."""
    def __init__(self):
        self.app_id = get_optional_secret("ADZUNA_APP_ID")
        self.app_key = get_optional_secret("ADZUNA_APP_KEY")
        
    def is_configured(self):
        return bool(self.app_id and self.app_key)
        
    def search(self, keyword_data, location="", remote_only=False, max_jobs=25):
        if not self.is_configured():
            return []
        # Placeholder for real Adzuna implementation
        print("Adzuna Provider called but not fully implemented.")
        return []

class OptionalSerpApiProvider(BaseJobSearchProvider):
    """Optional placeholder for SerpApi Google Jobs."""
    def __init__(self):
        self.api_key = get_optional_secret("SERPAPI_KEY")
        
    def is_configured(self):
        return bool(self.api_key)
        
    def search(self, keyword_data, location="", remote_only=False, max_jobs=25):
        if not self.is_configured():
            return []
        # Placeholder for real SerpApi implementation
        print("SerpApi Provider called but not fully implemented.")
        return []

def get_enabled_providers(gemini_api_key=None, gemini_model=None, results_per_portal=2):
    """Return list of active search providers. Gemini is always default."""
    providers = [
        GeminiGroundedSearchProvider(api_key=gemini_api_key, model=gemini_model, results_per_portal=results_per_portal)
    ]
    
    adzuna = OptionalAdzunaProvider()
    if adzuna.is_configured():
        providers.append(adzuna)
        
    serp = OptionalSerpApiProvider()
    if serp.is_configured():
        providers.append(serp)
        
    return providers
