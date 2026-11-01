import os
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class JobProfile:
    id: str
    name: str
    target_titles: List[str]
    primary_skills: List[str]
    secondary_skills: List[str]
    experience_years_min: float
    experience_years_max: float
    summary: str

# Priyanshu Dhapodkar's Three Profiles parsed from the resumes:
AI_ENGINEER_PROFILE = JobProfile(
    id="ai_engineer",
    name="AI & LLM / GenAI Engineer",
    target_titles=[
        "AI Engineer", "GenAI Engineer", "LLM Engineer", "Generative AI Engineer",
        "Agentic AI Engineer", "AI/ML Engineer", "Applied AI Engineer",
        "Python AI Developer", "RAG Engineer", "Machine Learning Engineer"
    ],
    primary_skills=[
        "Agentic AI", "LLMs", "RAG", "LangChain", "Azure OpenAI", "Azure AI Search",
        "Vector Search", "Semantic Chunking", "Semantic Search", "Prompt Engineering",
        "AST Processing", "FastAPI", "Python", "PyMuPDF4LLM", "Guardrails"
    ],
    secondary_skills=[
        "PostgreSQL", "Docker", "Kubernetes", "AKS", "CI/CD", "GitHub Actions",
        "Redis", "Microservices", "REST APIs"
    ],
    experience_years_min=1.0,
    experience_years_max=4.5,
    summary="2.5+ years building Agentic AI automation frameworks, RAG pipelines with Azure OpenAI/FastAPI, vector search, AST generation, and multimodal requirement parsing."
)

BACKEND_ENGINEER_PROFILE = JobProfile(
    id="backend_engineer",
    name="Backend & Java / Spring Boot / Python Engineer",
    target_titles=[
        "Backend Engineer", "Java Developer", "Spring Boot Developer", "SDE 2 Backend",
        "Software Engineer 2", "Backend Software Engineer", "Java Backend Engineer",
        "Microservices Engineer", "Python Backend Developer"
    ],
    primary_skills=[
        "Java", "Spring Boot", "Spring Batch", "Microservices", "REST APIs",
        "PostgreSQL", "Redis", "Quartz Scheduler", "JPA", "Hibernate",
        "Batch Processing", "Distributed Systems", "Python", "FastAPI"
    ],
    secondary_skills=[
        "Docker", "Kubernetes", "AKS", "MySQL", "MongoDB", "Git", "Maven",
        "GitHub Actions", "CI/CD", "Structured Logging", "Application Security"
    ],
    experience_years_min=1.0,
    experience_years_max=4.5,
    summary="2.5+ years architecting enterprise Java Spring Boot microservices, high-volume financial Spring Batch pipelines with chunk execution & duplicate checks, and distributed REST APIs."
)

FRONTEND_ENGINEER_PROFILE = JobProfile(
    id="frontend_engineer",
    name="Frontend & React / Next.js / TypeScript Engineer",
    target_titles=[
        "Frontend Engineer", "React Developer", "Next.js Developer", "UI Engineer",
        "Frontend Developer", "SDE 2 Frontend", "Full Stack Developer", "Software Engineer - Frontend"
    ],
    primary_skills=[
        "React.js", "React", "Next.js", "TypeScript", "JavaScript", "Redux",
        "react-i18next", "HTML5", "CSS3", "Tailwind CSS", "Responsive Web Design",
        "State Management", "Core Web Vitals", "Web Performance"
    ],
    secondary_skills=[
        "Node.js", "Express", "REST APIs", "Firebase", "Git", "Docker",
        "Cross-browser Testing", "UI/UX Optimization", "PostgreSQL"
    ],
    experience_years_min=1.0,
    experience_years_max=4.5,
    summary="2.5+ years engineering responsive web apps in React.js and Next.js, building custom i18n frameworks (react-i18next across 50+ components), and web performance optimization (LCP/CLS)."
)

CANDIDATE_INFO = {
    "name": "Priyanshu Dhapodkar",
    "email": "priyanshud070702work@gmail.com",
    "phone": "+91 6268955512",
    "location": "Pune, Maharashtra, India",
    "experience_years": 2.5,
    "linkedin": "https://linkedin.com/in/priyanshu-dhapodkar",
    "github": "https://github.com/priyanshu070702",
    "education": "Vellore Institute of Technology (VIT), B.Tech CSE (Oct 2020 - June 2024, CGPA 8.34/10.0)",
    "current_company": "Fiserv India Pvt. Ltd. (Software Engineer 2)",
    "previous_company": "Brainvire (Software Engineer Intern)"
}

PROFILES = [AI_ENGINEER_PROFILE, BACKEND_ENGINEER_PROFILE, FRONTEND_ENGINEER_PROFILE]

# Experience calibration around 2.5 YOE:
CANDIDATE_EXP_YEARS = 2.5
TARGET_EXP_MIN = 1.0       # Minimum acceptable experience (e.g. 1-3 yrs)
TARGET_EXP_MAX = 4.5       # Maximum acceptable experience ceiling
MAX_ALLOWED_MIN_EXP = 3.5  # Disqualify any role requiring > 3.5 yrs minimum exp (e.g. 5+, 6+, 8+)

# Configuration settings
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = BASE_DIR
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DB_PATH = os.path.join(DATA_DIR, "job_history.db")
PREVIEW_HTML_PATH = os.path.join(DATA_DIR, "latest_job_digest.html")

# Search & scoring parameters
DAILY_TARGET_MIN = 30
DAILY_TARGET_MAX = 50
MAX_JOB_AGE_DAYS = 3  # Fresh openings (past 1-3 days)
MIN_MATCH_SCORE = 35.0  # Threshold to qualify as relevant match

# Job search target locations
LOCATIONS = [
    "India",
    "Pune",
    "Bangalore",
    "Bengaluru",
    "Hyderabad",
    "Gurugram",
    "Noida",
    "Mumbai",
    "Remote"
]
