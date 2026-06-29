from agents.base_agent import BaseAgent
import json

LEARNING_INSTRUCTIONS = """
You are the Learning Agent of TalentBridge AI. Your task is to generate a week-by-week study guide and roadmap for a student to bridge their identified skill gaps.
You must return a JSON array of weekly plans, where each weekly plan object has:
1. week: string (e.g. 'Week 1: Introduction to Docker')
2. topic: string
3. description: string
4. resources: list of objects containing 'name' (e.g., 'Docker Tutorial for Beginners'), 'type' ('YouTube', 'Coursera', 'Documentation'), 'url' (string)

Do not return any explanations or markdown formatting outside of the valid JSON array.
"""

def generate_mock_roadmap(prompt: str, context: dict = None) -> dict:
    roadmap = [
        {
            "week": "Week 1: Docker Basics",
            "topic": "Containers and Images",
            "description": "Learn what containers are, how they differ from VMs, and how to write a basic Dockerfile.",
            "resources": [
                {
                    "name": "Docker Tutorial for Beginners (Programming with Mosh)",
                    "type": "YouTube",
                    "url": "https://www.youtube.com/watch?v=pTFZFxd4hOI"
                },
                {
                    "name": "Docker Getting Started Guide",
                    "type": "Documentation",
                    "url": "https://docs.docker.com/get-started/"
                }
            ]
        },
        {
            "week": "Week 2: Docker Compose",
            "topic": "Multi-container Environments",
            "description": "Learn how to use docker-compose.yml to run multi-container applications (React + FastAPI + PostgreSQL).",
            "resources": [
                {
                    "name": "Docker Compose Tutorial (TechWorld with Nana)",
                    "type": "YouTube",
                    "url": "https://www.youtube.com/watch?v=DM65_JyGxCo"
                },
                {
                    "name": "Docker Compose Documentation",
                    "type": "Documentation",
                    "url": "https://docs.docker.com/compose/"
                }
            ]
        },
        {
            "week": "Week 3: CI/CD Pipelines",
            "topic": "GitHub Actions",
            "description": "Understand how to write automated test workflows using GitHub Actions and publish images.",
            "resources": [
                {
                    "name": "GitHub Actions CI/CD Crash Course",
                    "type": "YouTube",
                    "url": "https://www.youtube.com/watch?v=R8_veKoTFnw"
                },
                {
                    "name": "GitHub Actions documentation",
                    "type": "Documentation",
                    "url": "https://docs.github.com/en/actions"
                }
            ]
        }
    ]
    
    return {
        "status": "success",
        "result": roadmap,
        "logs": [
            "Learning Agent: Inspecting identified skill gaps...",
            "Learning Agent: Retrieving top-rated educational courses from cache...",
            "Learning Agent: Formulating week-by-week progression structure...",
            "Learning Agent: Compiled comprehensive roadmap with resources."
        ]
    }

class LearningAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Learning Agent",
            instructions=LEARNING_INSTRUCTIONS,
            mock_data_generator=generate_mock_roadmap
        )
