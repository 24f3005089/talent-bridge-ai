from agents.base_agent import BaseAgent
from database import get_db_connection
import json

JOB_MATCH_INSTRUCTIONS = """
You are the Job Matching Agent of TalentBridge AI. Your task is to match a student's profile (skills, projects, education) with a list of available jobs.
You must return a JSON array of matched jobs, where each job object has:
1. id: integer (job_id)
2. title: string
3. company: string
4. match_score: integer (0-100)
5. explanation: string (explaining why they match, highlighting matching skills and missing skills)

Do not return any explanations or markdown formatting outside of the valid JSON array.
"""

def generate_mock_job_matches(prompt: str, context: dict = None) -> dict:
    # Build list of jobs from the DB to match against
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, skills, salary, company FROM jobs")
    jobs = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    # Parse candidate profile from prompt/context
    candidate_skills = ["Python", "React", "FastAPI", "SQL", "Git", "HTML/CSS"]
    try:
        if prompt:
            profile = json.loads(prompt)
            candidate_skills = profile.get("skills", candidate_skills)
    except Exception:
        pass
        
    matches = []
    for job in jobs:
        job_skills = json.loads(job["skills"])
        # Simple overlap score
        matching_skills = list(set(candidate_skills).intersection(set(job_skills)))
        missing_skills = list(set(job_skills).difference(set(candidate_skills)))
        
        score = int((len(matching_skills) / max(len(job_skills), 1)) * 100)
        
        # Build explanation
        explanation = f"Matches on {', '.join(matching_skills)}. Missing {', '.join(missing_skills)}."
        if not missing_skills:
            explanation = "Perfect match! Candidate has all required skills."
            
        matches.append({
            "id": job["id"],
            "title": job["title"],
            "company": job["company"],
            "match_score": score,
            "explanation": explanation
        })
        
    # Sort matches by score descending
    matches.sort(key=lambda x: x["match_score"], reverse=True)
    
    return {
        "status": "success",
        "result": matches,
        "logs": [
            "Job Agent: Querying SQLite database for active postings...",
            f"Job Agent: Found {len(jobs)} jobs in database.",
            f"Job Agent: Comparing candidate skills ({', '.join(candidate_skills)}) with job requirements...",
            "Job Agent: Ranked jobs by technical competency overlap."
        ]
    }

class JobAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Job Agent",
            instructions=JOB_MATCH_INSTRUCTIONS,
            mock_data_generator=generate_mock_job_matches
        )
