import os
import re
from typing import Dict, Any, Optional
from config import CANDIDATE_INFO, PROJECT_ROOT
from src.models import Job

RESUMES_DIR = os.path.join(PROJECT_ROOT, "data", "resumes")

def get_resume_path(profile_id: str) -> str:
    """Returns the absolute path to the targeted resume file for this profile."""
    # Check for PDF first, then fallback to JSON/TXT
    pdf_path = os.path.join(RESUMES_DIR, f"{profile_id}.pdf")
    if os.path.exists(pdf_path):
        return pdf_path

    # Fallback to json if pdf is not yet added
    json_path = os.path.join(RESUMES_DIR, f"{profile_id}.json")
    if os.path.exists(json_path):
        return json_path

    return os.path.join(RESUMES_DIR, f"{profile_id}.pdf")

def generate_cover_letter(job: Job, profile_id: str) -> str:
    """Generates a professional, targeted cover letter tailored to the job description and candidate's resume."""
    company = job.company if job.company and job.company != "Tech Company" else "your engineering team"
    title = job.title
    name = CANDIDATE_INFO["name"]
    email = CANDIDATE_INFO["email"]
    phone = CANDIDATE_INFO["phone"]
    linkedin = CANDIDATE_INFO["linkedin"]
    github = CANDIDATE_INFO["github"]

    if profile_id == "ai_engineer":
        body = f"""Dear Hiring Team at {company},

I am writing to express my strong interest in the {title} role. With over 2.5 years of software engineering experience specializing in Agentic AI, Large Language Models (LLMs), and RAG pipelines, I am excited about the opportunity to contribute to {company}'s AI initiatives.

At Fiserv, I architected and developed an enterprise SDLC Agentic AI Automation Framework that ingests software requirements from JIRA and Confluence to automate design documentation, AST logic generation, and automated test creation across 5+ SDLC stages. Additionally, I built an enterprise RAG platform using FastAPI and Azure OpenAI to parse complex multi-page financial reports, leveraging PyMuPDF4LLM, LangChain semantic chunking, and Azure AI Search for hybrid vector retrieval.

My core technical competencies include:
• AI & LLM Systems: Agentic AI, RAG, LangChain, Azure OpenAI, Vector & Semantic Search, Prompt Engineering, Guardrails
• Backend & API Engineering: Python, FastAPI, REST APIs, PostgreSQL, Redis, Microservices
• Cloud & DevOps: Docker, Azure Kubernetes Service (AKS), GitHub Actions CI/CD

I am passionate about building production-grade AI systems that solve real-world problems with reliability and performance. I would welcome the opportunity to discuss how my hands-on experience in Agentic AI and scalable architectures can add immediate value to {company}.

Thank you for your time and consideration.

Sincerely,
{name}
{email} | {phone}
LinkedIn: {linkedin}
GitHub: {github}"""

    elif profile_id == "backend_engineer":
        body = f"""Dear Hiring Team at {company},

I am writing to apply for the {title} position at {company}. With 2.5+ years of software engineering experience focused on enterprise Java Spring Boot microservices, high-volume batch processing, and distributed architectures, I am eager to contribute to your backend infrastructure.

Currently as a Software Engineer 2 at Fiserv, I develop high-throughput Spring Boot REST microservices and engineer fault-tolerant Spring Batch pipelines for financial transactions—incorporating chunk-oriented processing, duplicate validations, configurable retries, and structured logging. Over my tenure, I have resolved 40+ critical production issues, reduced client-reported defects by 30%, and remediated 20+ security vulnerabilities.

My technical toolkit includes:
• Backend Core: Java (17/21), Spring Boot, Spring Batch, Hibernate/JPA, RESTful APIs, Microservices
• Data & Caching: PostgreSQL, MySQL, MongoDB, Redis, Quartz Scheduling
• Scripting & Additional: Python, FastAPI, Docker, Kubernetes (AKS), CI/CD, Git

I thrive in building robust, performant, and secure backend systems that scale smoothly under high traffic. I would appreciate the opportunity to discuss how my backend and batch processing expertise aligns with {company}'s engineering goals.

Thank you for reviewing my application.

Sincerely,
{name}
{email} | {phone}
LinkedIn: {linkedin}
GitHub: {github}"""

    else:  # frontend_engineer
        body = f"""Dear Hiring Team at {company},

I am writing to express my enthusiasm for the {title} opening at {company}. With over 2.5 years of experience building modern, responsive, and high-performance web applications using React.js, Next.js, and TypeScript, I am keen to help craft exceptional user experiences for your products.

At Fiserv, I architected a custom multilingual localization framework using React.js and react-i18next across 50+ UI components and 10+ core enterprise modules, enabling seamless runtime English-French switching with optimized lazy-loading. In addition, I built SiteSync—an AI-powered web performance auditing platform in Next.js that analyzes route performance to optimize Core Web Vitals (LCP, CLS, TTI).

Key highlights of my frontend engineering background:
• Frameworks & Languages: React.js, Next.js, TypeScript, JavaScript (ES6+), HTML5, CSS3, Tailwind CSS
• State & Architecture: Redux, Context API, Component Modularization, RESTful API Integration
• Performance & Quality: Core Web Vitals optimization, Cross-browser testing, UI Security remediation

I am deeply committed to writing clean, maintainable frontend code and delivering snappy, accessible web interfaces. I look forward to the possibility of discussing how I can contribute to {company}'s design and engineering teams.

Thank you for your consideration.

Sincerely,
{name}
{email} | {phone}
LinkedIn: {linkedin}
GitHub: {github}"""

    return body.strip()

def get_screening_answers(job: Job, profile_id: str) -> Dict[str, str]:
    """Generates standard answers for common ATS screening and questionnaire fields."""
    notice_period = os.getenv("APPLY_NOTICE_PERIOD", "15 to 30 days (Negotiable)")
    curr_ctc = os.getenv("APPLY_CURRENT_CTC", "Confidential / As per industry standards")
    exp_ctc = os.getenv("APPLY_EXPECTED_CTC", "Market competitive / Open to discussion")

    return {
        "full_name": CANDIDATE_INFO["name"],
        "first_name": "Priyanshu",
        "last_name": "Dhapodkar",
        "email": CANDIDATE_INFO["email"],
        "phone": CANDIDATE_INFO["phone"],
        "location": CANDIDATE_INFO["location"],
        "city": "Pune",
        "country": "India",
        "linkedin": CANDIDATE_INFO["linkedin"],
        "github": CANDIDATE_INFO["github"],
        "total_experience": "2.5 years",
        "notice_period": notice_period,
        "current_ctc": curr_ctc,
        "expected_ctc": exp_ctc,
        "work_authorization": "Authorized to work in India (Indian Citizen) / Open to remote worldwide",
        "sponsorship_required": "No",
        "willing_to_relocate": "Yes (Open to Pune, Bangalore, Hyderabad, Mumbai, Delhi/NCR, and Remote)",
        "current_company": CANDIDATE_INFO["current_company"],
        "education": CANDIDATE_INFO["education"]
    }
