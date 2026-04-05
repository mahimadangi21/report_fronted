import re

DOMAIN_SKILLS = {
    "MERN Stack": ["react", "node", "express", "mongodb"],
    "Python Stack": ["python", "django", "flask"],
    "Business Analysis": ["agile", "scrum", "jira"]
}

def detect_domain(position: str, transcript: str) -> str:
    """Heuristically detects the domain based on position and transcript contents with strong position-first bias."""
    text = (position + " " + transcript).lower()
    p_lower = position.lower()
    
    domain_scores = {}
    for domain, skills in DOMAIN_SKILLS.items():
        score = 0
        # CRITICAL: If the position description literally contains the domain name words (e.g. "PHP"), grant high priority.
        domain_words = domain.lower().replace("/", " ").split()
        if any(dw in p_lower for dw in domain_words if len(dw) > 2):
            score += 30  # Massive priority for position title match
        
        # Check specific skills within position title
        if any(s in p_lower for s in skills):
            score += 20
            
        # Check transcript with boundaries
        for skill in skills:
            pattern = r'(?<![a-zA-Z0-9])' + re.escape(skill) + r'(?![a-zA-Z0-9])'
            if re.search(pattern, transcript.lower()):
                score += 1
        
        domain_scores[domain] = score
        
    sorted_domains = sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)
    if sorted_domains and sorted_domains[0][1] >= 5:
        return sorted_domains[0][0]
    return "General"

# TEST
print("TEST 1 (Position: MERN, Transcript: Python):", detect_domain("MERN Developer", "I know python and django"))
print("TEST 2 (Position: Python, Transcript: Python):", detect_domain("Python Developer", "I know python and django"))
print("TEST 3 (Position: Business Analyst, Transcript: Python):", detect_domain("Business Analyst", "I know python and django"))
