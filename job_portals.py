JOB_PORTALS = [
    {"name": "LinkedIn", "domain": "linkedin.com/jobs"},
    {"name": "Naukri", "domain": "naukri.com"},
    {"name": "Indeed", "domain": "indeed.com"},
    {"name": "Glassdoor", "domain": "glassdoor.com"},
    {"name": "Monster", "domain": "monster.com"},
    {"name": "Foundit", "domain": "foundit.in"},
    {"name": "Shine", "domain": "shine.com"},
    {"name": "TimesJobs", "domain": "timesjobs.com"},
    {"name": "Instahyre", "domain": "instahyre.com"},
    {"name": "Wellfound", "domain": "wellfound.com"},
    {"name": "Hirist", "domain": "hirist.com"},
    {"name": "CutShort", "domain": "cutshort.io"}
]

def get_portal_names() -> list[str]:
    """Return a list of portal names."""
    return [portal["name"] for portal in JOB_PORTALS]

def get_portal_domains() -> list[str]:
    """Return a list of portal domains."""
    return [portal["domain"] for portal in JOB_PORTALS]

def format_portals_for_prompt() -> str:
    """Format portals into a string for LLM prompts."""
    return ", ".join([f"{p['name']} ({p['domain']})" for p in JOB_PORTALS])
