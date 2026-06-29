from agents.base_agent import BaseAgent
import json

SKILL_GAP_INSTRUCTIONS = """
You are the Skill Gap Agent of TalentBridge AI. Your task is to compare a candidate's profile against a specific job description and identify missing skills.
You must return a JSON object with the following keys:
1. missing_skills: list of objects containing:
   - name: string (e.g. 'Docker')
   - priority: string ('High', 'Medium', 'Low')
   - impact: string (explanation of why this skill is needed for the role)
2. overall_assessment: string

Do not return any explanations or markdown formatting outside of the valid JSON object.
"""

def generate_mock_skill_gaps(prompt: str, context: dict = None) -> dict:
    # Try parsing context to find job and student skills
    job_title = "Full Stack Developer"
    missing = [
        {"name": "Docker", "priority": "High", "impact": "Critical for packaging and deploying web applications to production."},
        {"name": "Docker / containerization templates", "priority": "Medium", "impact": "Needed to containerize the FastAPI and React application."},
        {"name": "CI/CD (GitHub Actions)", "priority": "Low", "impact": "Important for setting up continuous integration testing pipeline."}
    ]
    
    # Customize if context is present
    if context:
        job = context.get("job", {})
        job_title = job.get("title", job_title)
        
    return {
        "status": "success",
        "result": {
            "missing_skills": missing,
            "overall_assessment": f"The candidate has strong fundamentals in Python, React and FastAPI, but lacks containerization (Docker) and deployment experiences necessary for the {job_title} role."
        },
        "logs": [
            "Skill Gap Agent: Aligning candidate profile with job requirements...",
            "Skill Gap Agent: Detected missing technical competencies (Docker, CI/CD).",
            "Skill Gap Agent: Evaluated impact of missing skills on day-to-day operations."
        ]
    }

class SkillGapAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Skill Gap Agent",
            instructions=SKILL_GAP_INSTRUCTIONS,
            mock_data_generator=generate_mock_skill_gaps
        )
