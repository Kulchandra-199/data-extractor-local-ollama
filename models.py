from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class ApplicationStatus(str, Enum):
    APPLIED = "applied"
    SCREENING = "screening"
    INTERVIEW = "interview"
    OFFER = "offer"
    HIRED = "hired"
    REJECTED = "rejected"

class UserRole(str, Enum):
    HR_MANAGER = "hr_manager"
    RECRUITER = "recruiter"
    HIRING_MANAGER = "hiring_manager"
    ADMIN = "admin"

class User(BaseModel):
    id: str
    name: str
    email: str
    role: UserRole
    company_id: Optional[str] = None
    skills: List[str] = []
    experience_years: int = 0

class Company(BaseModel):
    id: str
    name: str
    industry: str
    size: str  # small, medium, large
    location: str
    description: str

class Skill(BaseModel):
    id: str
    name: str
    category: str  # technical, soft, domain
    level: str  # beginner, intermediate, advanced

class Job(BaseModel):
    id: str
    title: str
    company_id: str
    description: str
    requirements: List[str]
    location: str
    salary_range: str
    job_type: str  # full-time, part-time, contract
    experience_level: str  # entry, mid, senior
    status: str  # open, closed, on-hold

class Candidate(BaseModel):
    id: str
    name: str
    email: str
    phone: Optional[str] = None
    location: str
    experience_years: int
    skills: List[str]
    education: str
    current_company: Optional[str] = None
    linkedin_url: Optional[str] = None

class Application(BaseModel):
    id: str
    candidate_id: str
    job_id: str
    status: ApplicationStatus
    applied_date: str
    notes: Optional[str] = None
    recruiter_id: Optional[str] = None

class ChatRequest(BaseModel):
    message: str = Field(..., description="User's natural language query")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context for the query")

class ChatResponse(BaseModel):
    answer: str = Field(..., description="AI-generated response")
    sources: List[Dict[str, Any]] = Field(..., description="Source information from the graph")
    confidence: float = Field(..., description="Confidence score of the response")

class GraphData(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

class DatabaseStats(BaseModel):
    total_users: int
    total_companies: int
    total_jobs: int
    total_candidates: int
    total_applications: int
    total_skills: int
