from agents.base_agent import BaseAgent
import json

RESUME_INSTRUCTIONS = """
You are the Resume Agent of TalentBridge AI. Your task is to parse the text of a candidate's resume and extract structured information in JSON format.
You must return a JSON object with the following keys:
1. name: string
2. email: string
3. education: list of objects containing 'school', 'degree', 'year'
4. skills: list of strings (programming languages, frameworks, databases, tools)
5. projects: list of objects containing 'title', 'description', 'technologies' (list of strings)
6. experience: list of objects containing 'role', 'company', 'duration', 'description'

Do not return any explanations or markdown formatting outside of the valid JSON object.
"""

def generate_mock_resume_data(prompt: str, context: dict = None) -> dict:
    # High-quality mock resume analysis
    mock_profile = {
        "name": "Jane Doe",
        "email": "jane.doe@vibeuniversity.edu",
        "education": [
            {
                "school": "Vibe University",
                "degree": "B.S. in Computer Science",
                "year": "2026 (Expected)"
            }
        ],
        "skills": ["Python", "React", "FastAPI", "SQL", "Git", "HTML/CSS"],
        "projects": [
            {
                "title": "FastAPI Chat Service",
                "description": "Developed a real-time web socket based chat server with token authentication.",
                "technologies": ["Python", "FastAPI", "WebSockets", "SQLite"]
            },
            {
                "title": "Interactive Portfolio Dashboard",
                "description": "Created a responsive personal portfolio dashboard highlighting student projects and coding milestones.",
                "technologies": ["React", "CSS Variables", "Vite"]
            }
        ],
        "experience": [
            {
                "role": "Software Engineering Intern",
                "company": "Local Tech Solutions",
                "duration": "Summer 2025 (3 months)",
                "description": "Assisted in migratig legacy REST endpoints to FastAPI and styling frontend components."
            }
        ]
    }
    
    return {
        "status": "success",
        "result": mock_profile,
        "logs": [
            "Resume Agent: Reading uploaded resume file...",
            "Resume Agent: Running OCR and layout analysis...",
            "Resume Agent: Successfully extracted structure (Education, Skills, Projects, Experience).",
            "Resume Agent: Verified schema compliance."
        ]
    }

class ResumeAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Resume Agent",
            instructions=RESUME_INSTRUCTIONS,
            mock_data_generator=generate_mock_resume_data
        )
