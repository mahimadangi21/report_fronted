import re
from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from textblob import TextBlob

# Predefined Dictionaries for skills
TECHNICAL_SKILLS = [
    # Backend & General Programming
    # Basic Web & Core IT
    "html", "css", "sql", "git", "docker", "aws", "json", "api", "rest", "restful", "http", "oauth", "postman", "swagger", "bash", "linux", "terminal", "powershell",
    
    "python", "asyncio", "celery", "pytest", "boto3", "sqlalchemy", "drf", "fastapi", "django", "flask", "pydantic", "gunicorn", "rest framework",
    "java", "spring boot", "hibernate", "maven", "jpa", "junit", "microservices", "jdbc", "tomcat", "struts", "quarkus", "micronaut",
    "php", "laravel", "symfony", "codeigniter", "wordpress", "magento", "drupal", "phpmysql",
    "c#", ".net core", "asp.net", "entity framework", "blazor", "wpf", "wcf", "azure functions",
    "c++", "c language", "embedded c", "rust", "go", "golang", "ruby on rails", "elixir", "scala",

    # Frontend / Web
    "react", "react.js", "reactjs", "node", "node.js", "nodejs", "express", "express.js", "javascript", "typescript", "mern", "mongodb", "redux", "jwt", "mongoose", "socket.io", "next.js", "graphql",
    "angular", "vue", "vue.js", "svelte", "jquery", "bootstrap", "tailwind css", "sass", "web sockets", "npm", "webpack", "babel",

    # Mobile Development
    "swift", "objective-c", "ios", "android", "kotlin", "java android", "flutter", "react native", "dart", "xamarin", "ionic", "pwa",

    # Database & Data Engineering
    "sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch", "cassandra", "mariadb", "oracle", "sqllite",
    "pandas", "numpy", "data engineering", "etl", "elt", "hadoop", "spark", "pyspark", "apache airflow", "glue", "dbt", "redshift", "bigquery", "prefect", "data warehouse", "data lake", "nosql", "databricks", "snowflake",

    # AI / ML / DS
    "ai", "ml", "machine learning", "deep learning", "nlp", "tensorflow", "pytorch", "opencv", "spacy", "scikit-learn", "transformers", "gans", "lstms", "neural networks", "supervised learning", "unsupervised learning", "reinforcement learning",
    "computer vision", "llm", "bert", "genai", "prompt engineering", "langchain", "llama", "hugging face",

    # Cloud / DevOps / Infra
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s", "terraform", "ansible", "jenkins", "git", "github", "gitlab", "bitbucket",
    "linux", "bash", "powershell", "devops", "ci/cd", "monitoring", "prometheus", "grafana", "splunk", "elk", "cloud native", "serverless",

    # QA & Testing
    "quality assurance", "qa", "manual testing", "automation testing", "selenium", "appium", "cypress", "postman", "jmeter", "regression testing", "sanity testing", "smoke testing", "black box", "white box", "api testing", "test driven development", "tdd", "bdd",

    # UI/UX & Design
    "ui/ux", "user interface", "user experience", "figma", "adobe xd", "sketch", "photoshop", "illustrator", "wireframing", "prototyping", "design systems", "interaction design", "user research", "accessibility", "responsive design",

    # Cybersecurity
    "cybersecurity", "information security", "penetration testing", "ethical hacking", "siem", "soc", "encryption", "firewalls", "vulnerability assessment", "compliance", "iso 27001", "nist", "cloud security",

    # Management & Business
    "business analysis", "brd", "frd", "srs", "bpmn", "uml", "rtm", "user stories", "acceptance criteria", "power bi", "advanced excel", "roi", "swot analysis", "stakeholder management", "requirement elicitation", "gap analysis", "root cause analysis",
    "agile", "scrum", "kanban", "sprint", "jira", "confluence", "product management", "roadmap", "mrp", "market research", "pmp", "project management",
    "digital marketing", "seo", "sem", "content strategy", "brand management", "crm", "salesforce", "lead generation", "market analysis", "google analytics"
]

# Domain-specific skill groupings for better analysis
DOMAIN_SKILLS = {
    "Python Stack": ["python", "asyncio", "celery", "django", "flask", "fastapi", "drf", "sqlalchemy", "numpy", "pandas", "sql", "api", "git", "rest"],
    "MERN Stack": ["mongodb", "express", "react", "node", "javascript", "typescript", "mern", "html", "css", "api", "redux", "jwt", "mongoose", "rest", "restful"],
    "Java Backend": ["java", "spring boot", "hibernate", "maven", "microservices", "jpa", "jdbc", "sql", "api", "git", "docker", "rest"],
    "PHP Stack": ["php", "laravel", "symfony", "codeigniter", "wordpress", "magento", "mysql", "sql", "html", "css", "api", "rest"],
    "Data Engineering": ["data engineering", "etl", "elt", "spark", "sql", "pandas", "pyspark", "hadoop", "airflow", "glue", "dbt", "redshift", "bigquery", "snowflake", "databricks"],
    "Cloud / DevOps": ["docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ansible", "jenkins", "devops", "ci/cd", "linux", "cloud"],
    "AI / ML": ["ai", "ml", "machine learning", "deep learning", "nlp", "tensorflow", "pytorch", "opencv", "scikit-learn", "transformers", "llm", "python", "data science"],
    "Android Dev": ["android", "kotlin", "java", "flutter", "dart", "gradle", "mvvm", "retrofit", "firebase", "sqlite", "api", "rest"],
    "Cyber Security": ["security", "cybersecurity", "pentesting", "owasp", "encryption", "networking", "firewall", "ids", "ips", "metasploit", "wireshark", "nmap", "vulnerability"],
    "Business Analysis": ["business analysis", "analysis", "stakeholder", "requirement", "brd", "frd", "srs", "bpmn", "uml", "user stories", "agile", "scrum", "jira", "power bi", "excel", "process", "workflow", "documentation"],
    "Management": ["leadership", "scrum", "agile", "resource management", "stakeholder management", "project planning", "roadmap", "pmp", "kanban"],
    "QA Engineering": ["quality assurance", "qa", "automation", "selenium", "selenium webdriver", "cypress", "junit", "testng", "manual testing", "bug tracking", "git", "regression", "smoke"]
}

SOFT_SKILLS = [
    "communication", "leadership", "teamwork", "problem solving", "critical thinking",
    "adaptability", "time management", "conflict resolution", "creativity",
    "collaboration", "empathy", "work ethic", "attention to detail", "emotional intelligence"
]

def clean_text(text: str) -> str:
    """Simple text cleaning using regex."""
    if not text:
        return ""
    # Lowercase
    text = text.lower()
    # Remove punctuation
    text = re.sub(r'[^a-z0-9\s#\.]', ' ', text) # Keep # for C#, . for .NET
    # Basic tokenization and removal of extra spaces
    tokens = text.split()
    return ' '.join(tokens)

def compute_similarity(text1: str, text2: str) -> float:
    """Computes cosine similarity between two texts using TF-IDF."""
    if not text1.strip() or not text2.strip():
        return 0.0
    text1_clean = clean_text(text1)
    text2_clean = clean_text(text2)
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform([text1_clean, text2_clean])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        # Return percentage (0 to 100)
        return float(similarity) * 100
    except Exception:
        return 0.0

def extract_skills(text: str) -> Tuple[List[str], List[str]]:
    """Extracts technical and soft skills by keyword matching, with robust negation handling."""
    text_clean = text.lower()
    
    # Comprehensive negation patterns to avoid false strengths
    negations = [
        "don't know", "don t know", "no idea", "not sure", "not aware",
        "never used", "haven't used", "haven t used", "lack knowledge",
        "zero experience", "don't have", "don t have", "no knowledge",
        "limited experience", "hardly used", "don't think", "don t think",
        "not really used", "only simple", "no expertise", "haven't worked",
        "haven t worked", "don't work with", "don t work with", "basic idea", "theoretical knowledge only"
    ]

    found_tech = []
    # To handle overlapping skills like 'java' and 'java android', we sort by length descending
    sorted_tech_skills = sorted(TECHNICAL_SKILLS, key=len, reverse=True)
    
    for skill in sorted_tech_skills:
        # Avoid double matching if a longer version already matched
        already_matched = False
        for matched in found_tech:
            if skill in matched:
                already_matched = True
                break
        if already_matched: continue

        # Use lookbehind/lookahead for boundaries (better than \b for C#, .NET etc)
        pattern = r'(?<![a-zA-Z0-9])' + re.escape(skill) + r'(?![a-zA-Z0-9])'
        matches = list(re.finditer(pattern, text_clean))
        
        for m in matches:
            start = m.start()
            # Check preceding 45 characters for negations
            window_start = max(0, start - 45)
            preceding_context = text_clean[window_start:start]
            
            is_negated = any(neg in preceding_context for neg in negations)
            if not is_negated:
                found_tech.append(skill)
                break
            
    found_soft = []
    for skill in SOFT_SKILLS:
        pattern = r'(?<![a-zA-Z0-9])' + re.escape(skill) + r'(?![a-zA-Z0-9])'
        if re.search(pattern, text_clean):
            found_soft.append(skill)
            
    return list(set(found_tech)), list(set(found_soft))

def analyze_sentiment(text: str) -> Tuple[str, float]:
    """Analyzes sentiment using TextBlob with safety fallback."""
    if not text or len(text.strip()) < 5:
        return "Neutral", 0.0
    try:
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        if polarity > 0.1:
            sentiment = "Positive"
        elif polarity < -0.1:
            sentiment = "Negative"
        else:
            sentiment = "Neutral"
        return sentiment, polarity
    except Exception as e:
        print(f"Sentiment Analysis Error: {e}")
        return "Neutral", 0.0

def calculate_keyword_density_score(text: str, keywords: List[str]) -> float:
    """Approximates a resume score based on density of matching keywords."""
    text_clean = clean_text(text)
    if not text_clean or not keywords:
        return 0.0
    count = 0
    for kw in keywords:
        if kw in text_clean:
            count += 1
    # Let's say max expected keywords to get 100% is dynamically based on provided keywords
    max_expected = max(1, len(keywords) * 0.5) 
    score = (count / max_expected) * 100
    return min(100.0, score)

def detect_domain(position: str, transcript: str) -> str:
    """Heuristically detects the domain based on position and transcript contents with absolute position-first priority."""
    p_lower = position.lower()
    t_lower = transcript.lower()
    
    domain_scores = {}
    for domain, skills in DOMAIN_SKILLS.items():
        score = 0
        # 1. Primary Word Matching (e.g. "PHP" in "PHP Developer")
        # Higher priority for exact domain-name words in the position title.
        domain_name_words = domain.lower().replace("/", " ").split()
        for dw in domain_name_words:
            if len(dw) > 2 and dw in p_lower:
                score += 100  # Overwhelming priority for title match
        
        # 2. Skill-based Role Matching (e.g. "React" in "Frontend Developer")
        # Increase weight for any domain-specific skill found in the job title.
        for skill in skills:
            pattern = r'(?<![a-zA-Z0-9])' + re.escape(skill) + r'(?![a-zA-Z0-9])'
            if re.search(pattern, p_lower):
                score += 50
            
        # 3. Transcript evidence (lower weight than position context)
        for skill in skills:
            pattern = r'(?<![a-zA-Z0-9])' + re.escape(skill) + r'(?![a-zA-Z0-9])'
            if re.search(pattern, t_lower):
                score += 2
        
        domain_scores[domain] = score
        
    # Sort and pick the highest scoring domain
    sorted_domains = sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)
    
    # Return the detected domain or "General" as a fallback
    if sorted_domains and sorted_domains[0][1] >= 5:
        return sorted_domains[0][0]
    return "General"
