from agents.base_agent import BaseAgent
import json

ANALYTICS_INSTRUCTIONS = """
You are the Analytics Agent of TalentBridge AI. Your task is to process candidate database records and application states to generate recruitment metrics.
You must return a JSON object with the following keys:
1. hiring_funnel: object with keys 'applied', 'screened', 'shortlisted', 'interviewing', 'offered' mapped to integers
2. average_score: float (mean applicant score)
3. skill_distribution: list of objects with 'skill' and 'count' (e.g. [{"skill": "Python", "count": 12}])
4. time_to_hire_days: integer
5. top_universities: list of strings

Do not return any explanations or markdown formatting outside of the valid JSON object.
"""

def generate_mock_analytics(prompt: str, context: dict = None) -> dict:
    analytics_data = {
        "hiring_funnel": {
            "applied": 45,
            "screened": 28,
            "shortlisted": 12,
            "interviewing": 5,
            "offered": 2
        },
        "average_score": 78.4,
        "skill_distribution": [
            {"skill": "Python", "count": 38},
            {"skill": "React", "count": 29},
            {"skill": "FastAPI", "count": 22},
            {"skill": "SQL", "count": 20},
            {"skill": "Docker", "count": 14},
            {"skill": "Git", "count": 35}
        ],
        "time_to_hire_days": 18,
        "top_universities": [
            "Vibe University",
            "Stanford University",
            "UC Berkeley",
            "Carnegie Mellon University"
        ]
    }
    
    return {
        "status": "success",
        "result": analytics_data,
        "logs": [
            "Analytics Agent: Pulling system-wide application records...",
            "Analytics Agent: Aggregating skill frequencies across all student resumes...",
            "Analytics Agent: Computing funnel conversion rates and average candidate scores.",
            "Analytics Agent: Generated visual statistics package."
        ]
    }

class AnalyticsAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Analytics Agent",
            instructions=ANALYTICS_INSTRUCTIONS,
            mock_data_generator=generate_mock_analytics
        )
