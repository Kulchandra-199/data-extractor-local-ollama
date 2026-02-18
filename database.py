import os
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase
from dotenv import load_dotenv
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Neo4jDatabase:
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.user = os.getenv("NEO4J_USER", "neo4j")
        self.password = os.getenv("NEO4J_PASSWORD", "password")
        self.driver = None
        
    def connect(self):
        """Establish connection to Neo4j database"""
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            # Test connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info("Successfully connected to Neo4j")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            return False
    
    def close(self):
        """Close the database connection"""
        if self.driver:
            self.driver.close()
    
    def create_constraints(self):
        """Create unique constraints for the graph"""
        with self.driver.session() as session:
            constraints = [
                "CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE",
                "CREATE CONSTRAINT company_id IF NOT EXISTS FOR (c:Company) REQUIRE c.id IS UNIQUE",
                "CREATE CONSTRAINT job_id IF NOT EXISTS FOR (j:Job) REQUIRE j.id IS UNIQUE",
                "CREATE CONSTRAINT candidate_id IF NOT EXISTS FOR (c:Candidate) REQUIRE c.id IS UNIQUE",
                "CREATE CONSTRAINT skill_id IF NOT EXISTS FOR (s:Skill) REQUIRE s.id IS UNIQUE",
                "CREATE CONSTRAINT application_id IF NOT EXISTS FOR (a:Application) REQUIRE a.id IS UNIQUE"
            ]
            
            for constraint in constraints:
                try:
                    session.run(constraint)
                except Exception as e:
                    logger.warning(f"Constraint creation warning: {e}")
    
    def clear_database(self):
        """Clear all data from the database"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            logger.info("Database cleared")
    
    def create_dummy_data(self):
        """Create sample data for the ATS system"""
        with self.driver.session() as session:
            # Create companies
            companies = [
                {
                    "id": "comp_001",
                    "name": "TechCorp Solutions",
                    "industry": "Technology",
                    "size": "large",
                    "location": "San Francisco, CA",
                    "description": "Leading software development company"
                },
                {
                    "id": "comp_002", 
                    "name": "DataFlow Analytics",
                    "industry": "Data Science",
                    "size": "medium",
                    "location": "New York, NY",
                    "description": "Data analytics and consulting firm"
                },
                {
                    "id": "comp_003",
                    "name": "GreenTech Innovations",
                    "industry": "Clean Energy",
                    "size": "small",
                    "location": "Austin, TX",
                    "description": "Sustainable energy solutions startup"
                }
            ]
            
            for company in companies:
                session.run("""
                    CREATE (c:Company {
                        id: $id, name: $name, industry: $industry, 
                        size: $size, location: $location, description: $description
                    })
                """, company)
            
            # Create skills
            skills = [
                {"id": "skill_001", "name": "Python", "category": "technical", "level": "advanced"},
                {"id": "skill_002", "name": "JavaScript", "category": "technical", "level": "intermediate"},
                {"id": "skill_003", "name": "React", "category": "technical", "level": "advanced"},
                {"id": "skill_004", "name": "Machine Learning", "category": "technical", "level": "advanced"},
                {"id": "skill_005", "name": "SQL", "category": "technical", "level": "intermediate"},
                {"id": "skill_006", "name": "Leadership", "category": "soft", "level": "advanced"},
                {"id": "skill_007", "name": "Communication", "category": "soft", "level": "intermediate"},
                {"id": "skill_008", "name": "Project Management", "category": "soft", "level": "advanced"}
            ]
            
            for skill in skills:
                session.run("""
                    CREATE (s:Skill {
                        id: $id, name: $name, category: $category, level: $level
                    })
                """, skill)
            
            # Create users
            users = [
                {
                    "id": "user_001",
                    "name": "Sarah Johnson",
                    "email": "sarah.j@techcorp.com",
                    "role": "hr_manager",
                    "company_id": "comp_001",
                    "skills": ["Leadership", "Communication"],
                    "experience_years": 8
                },
                {
                    "id": "user_002",
                    "name": "Mike Chen",
                    "email": "mike.c@techcorp.com", 
                    "role": "recruiter",
                    "company_id": "comp_001",
                    "skills": ["Communication", "Project Management"],
                    "experience_years": 5
                },
                {
                    "id": "user_003",
                    "name": "Lisa Rodriguez",
                    "email": "lisa.r@dataflow.com",
                    "role": "hiring_manager",
                    "company_id": "comp_002",
                    "skills": ["Machine Learning", "Leadership"],
                    "experience_years": 10
                }
            ]
            
            for user in users:
                session.run("""
                    CREATE (u:User {
                        id: $id, name: $name, email: $email, role: $role,
                        company_id: $company_id, experience_years: $experience_years
                    })
                """, user)
                
                # Create relationships
                session.run("""
                    MATCH (u:User {id: $user_id})
                    MATCH (c:Company {id: $company_id})
                    CREATE (u)-[:WORKS_FOR]->(c)
                """, {"user_id": user["id"], "company_id": user["company_id"]})
                
                for skill_name in user["skills"]:
                    session.run("""
                        MATCH (u:User {id: $user_id})
                        MATCH (s:Skill {name: $skill_name})
                        CREATE (u)-[:HAS_SKILL]->(s)
                    """, {"user_id": user["id"], "skill_name": skill_name})
            
            # Create jobs
            jobs = [
                {
                    "id": "job_001",
                    "title": "Senior Python Developer",
                    "company_id": "comp_001",
                    "description": "Lead backend development for scalable applications",
                    "requirements": ["Python", "SQL", "Leadership"],
                    "location": "San Francisco, CA",
                    "salary_range": "$120k-$180k",
                    "job_type": "full-time",
                    "experience_level": "senior",
                    "status": "open"
                },
                {
                    "id": "job_002",
                    "title": "Frontend React Developer",
                    "company_id": "comp_001",
                    "description": "Build modern user interfaces with React",
                    "requirements": ["JavaScript", "React"],
                    "location": "San Francisco, CA",
                    "salary_range": "$90k-$130k",
                    "job_type": "full-time",
                    "experience_level": "mid",
                    "status": "open"
                },
                {
                    "id": "job_003",
                    "title": "Data Scientist",
                    "company_id": "comp_002",
                    "description": "Develop ML models for business insights",
                    "requirements": ["Python", "Machine Learning", "SQL"],
                    "location": "New York, NY",
                    "salary_range": "$110k-$160k",
                    "job_type": "full-time",
                    "experience_level": "senior",
                    "status": "open"
                }
            ]
            
            for job in jobs:
                session.run("""
                    CREATE (j:Job {
                        id: $id, title: $title, company_id: $company_id,
                        description: $description, location: $location,
                        salary_range: $salary_range, job_type: $job_type,
                        experience_level: $experience_level, status: $status
                    })
                """, job)
                
                # Create relationships
                session.run("""
                    MATCH (j:Job {id: $job_id})
                    MATCH (c:Company {id: $company_id})
                    CREATE (j)-[:POSTED_BY]->(c)
                """, {"job_id": job["id"], "company_id": job["company_id"]})
                
                for req in job["requirements"]:
                    session.run("""
                        MATCH (j:Job {id: $job_id})
                        MATCH (s:Skill {name: $skill_name})
                        CREATE (j)-[:REQUIRES]->(s)
                    """, {"job_id": job["id"], "skill_name": req})
            
            # Create candidates
            candidates = [
                {
                    "id": "cand_001",
                    "name": "Alex Thompson",
                    "email": "alex.t@email.com",
                    "location": "San Francisco, CA",
                    "experience_years": 7,
                    "skills": ["Python", "React", "SQL"],
                    "education": "MS Computer Science",
                    "current_company": "Previous Tech Inc"
                },
                {
                    "id": "cand_002",
                    "name": "Maria Garcia",
                    "email": "maria.g@email.com",
                    "location": "New York, NY",
                    "experience_years": 5,
                    "skills": ["JavaScript", "React", "Communication"],
                    "education": "BS Software Engineering",
                    "current_company": "Web Solutions Ltd"
                },
                {
                    "id": "cand_003",
                    "name": "David Kim",
                    "email": "david.k@email.com",
                    "location": "Austin, TX",
                    "experience_years": 12,
                    "skills": ["Python", "Machine Learning", "Leadership"],
                    "education": "PhD Computer Science",
                    "current_company": "AI Research Corp"
                }
            ]
            
            for candidate in candidates:
                session.run("""
                    CREATE (c:Candidate {
                        id: $id, name: $name, email: $email, location: $location,
                        experience_years: $experience_years, education: $education,
                        current_company: $current_company
                    })
                """, candidate)
                
                for skill_name in candidate["skills"]:
                    session.run("""
                        MATCH (c:Candidate {id: $candidate_id})
                        MATCH (s:Skill {name: $skill_name})
                        CREATE (c)-[:HAS_SKILL]->(s)
                    """, {"candidate_id": candidate["id"], "skill_name": skill_name})
            
            # Create applications
            applications = [
                {
                    "id": "app_001",
                    "candidate_id": "cand_001",
                    "job_id": "job_001",
                    "status": "interview",
                    "applied_date": "2024-01-15",
                    "recruiter_id": "user_002"
                },
                {
                    "id": "app_002",
                    "candidate_id": "cand_002",
                    "job_id": "job_002",
                    "status": "screening",
                    "applied_date": "2024-01-20",
                    "recruiter_id": "user_002"
                },
                {
                    "id": "app_003",
                    "candidate_id": "cand_003",
                    "job_id": "job_003",
                    "status": "offer",
                    "applied_date": "2024-01-10",
                    "recruiter_id": "user_003"
                }
            ]
            
            for app in applications:
                session.run("""
                    CREATE (a:Application {
                        id: $id, candidate_id: $candidate_id, job_id: $job_id,
                        status: $status, applied_date: $applied_date,
                        recruiter_id: $recruiter_id
                    })
                """, app)
                
                # Create relationships
                session.run("""
                    MATCH (a:Application {id: $app_id})
                    MATCH (c:Candidate {id: $candidate_id})
                    CREATE (c)-[:APPLIED_TO]->(a)
                """, {"app_id": app["id"], "candidate_id": app["candidate_id"]})
                
                session.run("""
                    MATCH (a:Application {id: $app_id})
                    MATCH (j:Job {id: $job_id})
                    CREATE (a)-[:FOR_JOB]->(j)
                """, {"app_id": app["id"], "job_id": app["job_id"]})
                
                if app["recruiter_id"]:
                    session.run("""
                        MATCH (a:Application {id: $app_id})
                        MATCH (u:User {id: $recruiter_id})
                        CREATE (u)-[:MANAGES]->(a)
                    """, {"app_id": app["id"], "recruiter_id": app["recruiter_id"]})
            
            logger.info("Dummy data created successfully")
    
    def get_graph_data(self) -> Dict[str, Any]:
        """Get graph data for visualization"""
        with self.driver.session() as session:
            # Get all nodes
            nodes_result = session.run("""
                MATCH (n)
                RETURN labels(n)[0] as label, n.id as id, n.name as name, 
                       n.title as title, n.email as email, n.industry as industry
            """)
            
            nodes = []
            for record in nodes_result:
                node = {
                    "id": record["id"],
                    "label": record["label"],
                    "name": record["name"] or record["title"] or record["email"] or record["industry"] or record["id"]
                }
                nodes.append(node)
            
            # Get all relationships
            edges_result = session.run("""
                MATCH (a)-[r]->(b)
                RETURN a.id as source, b.id as target, type(r) as type
            """)
            
            edges = []
            for record in edges_result:
                edge = {
                    "source": record["source"],
                    "target": record["target"],
                    "type": record["type"]
                }
                edges.append(edge)
            
            return {"nodes": nodes, "edges": edges}
    
    def get_stats(self) -> Dict[str, int]:
        """Get database statistics"""
        with self.driver.session() as session:
            stats = {}
            node_types = ["User", "Company", "Job", "Candidate", "Application", "Skill"]
            
            for node_type in node_types:
                result = session.run(f"MATCH (n:{node_type}) RETURN count(n) as count")
                count = result.single()["count"]
                # Handle special case for Company -> companies
                if node_type == "Company":
                    stats["total_companies"] = count
                else:
                    stats[f"total_{node_type.lower()}s"] = count
            
            return stats
    
    def search_candidates(self, skills: List[str], experience_min: int = 0) -> List[Dict[str, Any]]:
        """Search candidates by skills and experience"""
        with self.driver.session() as session:
            query = """
                MATCH (c:Candidate)-[:HAS_SKILL]->(s:Skill)
                WHERE s.name IN $skills AND c.experience_years >= $experience_min
                WITH c, count(DISTINCT s) as skill_matches
                WHERE skill_matches >= $min_skills
                RETURN c.id as id, c.name as name, c.email as email,
                       c.experience_years as experience, c.location as location,
                       c.education as education, skill_matches
                ORDER BY skill_matches DESC, c.experience_years DESC
            """
            
            result = session.run(query, {
                "skills": skills,
                "experience_min": experience_min,
                "min_skills": max(1, len(skills) // 2)  # At least half of required skills
            })
            
            return [dict(record) for record in result]
    
    def get_job_applications(self, job_id: str) -> List[Dict[str, Any]]:
        """Get all applications for a specific job"""
        with self.driver.session() as session:
            query = """
                MATCH (a:Application)-[:FOR_JOB]->(j:Job {id: $job_id})
                MATCH (c:Candidate)-[:APPLIED_TO]->(a)
                OPTIONAL MATCH (u:User)-[:MANAGES]->(a)
                RETURN a.id as application_id, a.status as status, a.applied_date as applied_date,
                       c.name as candidate_name, c.email as candidate_email,
                       c.experience_years as experience, u.name as recruiter_name
                ORDER BY a.applied_date DESC
            """
            
            result = session.run(query, {"job_id": job_id})
            return [dict(record) for record in result]
    
    def get_company_jobs(self, company_id: str) -> List[Dict[str, Any]]:
        """Get all jobs posted by a company"""
        with self.driver.session() as session:
            query = """
                MATCH (j:Job)-[:POSTED_BY]->(c:Company {id: $company_id})
                RETURN j.id as id, j.title as title, j.description as description,
                       j.location as location, j.salary_range as salary_range,
                       j.job_type as job_type, j.experience_level as experience_level,
                       j.status as status
                ORDER BY j.status, j.title
            """
            
            result = session.run(query, {"company_id": company_id})
            return [dict(record) for record in result]
