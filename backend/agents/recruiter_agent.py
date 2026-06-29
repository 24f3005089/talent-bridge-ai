from agents.base_agent import BaseAgent
import json

RECRUITER_INSTRUCTIONS = """
You are the Recruiter Agent of TalentBridge AI. Your task is to rank a list of candidates against a job description and explain your reasoning.
You must return a JSON array of candidates, where each candidate object contains:
1. id: integer (student_id)
2. name: string
3. score: integer (0-100)
4. reasoning: string (explaining why they got this score, highlighting strengths and minor weaknesses)

Do not return any explanations or markdown formatting outside of the valid JSON array.
"""

def generate_mock_recruiter_rankings(prompt: str, context: dict = None) -> dict:
    # High-quality mock recruiter ranking of candidates
    rankings = [
        {
            "id": 1,
            "name": "Jane Doe",
            "score": 91,
            "reasoning": "Strong technical skills in FastAPI, React and Python. Handled WebSocket communication in portfolio projects. Weakness: lacks experience deploying containerized microservices in production (Docker)."
        },
        {
            "id": 2,
            "name": "Alex Smith",
            "score": 75,
            "reasoning": "Solid frontend developer with React skills. Understood styling and basic REST API consumption. Weakness: lacks python and database optimization skills required for core backend tasks."
        },
        {
            "id": 3,
            "name": "Bob Johnson",
            "score": 58,
            "reasoning": "Familiar with Python scripting and basic Git. Weakness: no professional React/FastAPI experience and lacks system design portfolio items."
        }
    ]
    
    return {
        "status": "success",
        "result": rankings,
        "logs": [
            "Recruiter Agent: Parsing Job Description requirements...",
            "Recruiter Agent: Fetching all applicant profiles for this posting...",
            "Recruiter Agent: Running cross-validation matching logic...",
            "Recruiter Agent: Generated candidate scores and detailed rationale summaries."
        ]
    }

class RecruiterAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Recruiter Agent",
            instructions=RECRUITER_INSTRUCTIONS,
            mock_data_generator=generate_mock_recruiter_rankings
        )
