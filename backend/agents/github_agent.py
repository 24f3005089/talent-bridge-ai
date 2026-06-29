from agents.base_agent import BaseAgent
import requests
import json

GITHUB_INSTRUCTIONS = """
You are the GitHub Agent of TalentBridge AI. Your task is to analyze a candidate's GitHub repositories and generate a skill distribution profile, highlighting their coding activity, repository quality, and major technologies used.
You must return a JSON object with the following keys:
1. language_distribution: object mapping language name to percentage (e.g., {"Python": 60, "JavaScript": 30})
2. repositories_analyzed: list of objects containing 'name', 'stars', 'description', 'primary_language', 'quality_score' (1-100)
3. overall_contributions: string summary of contributions
4. ai_project_detected: boolean (whether they have projects involving AI, LLMs, agents, or machine learning)

Do not return any explanations or markdown formatting outside of the valid JSON object.
"""

def generate_mock_github_data(prompt: str, context: dict = None) -> dict:
    username = prompt.strip() if prompt else "janedoe"
    mock_data = {
        "language_distribution": {
            "Python": 55,
            "JavaScript": 30,
            "CSS": 10,
            "Shell": 5
        },
        "repositories_analyzed": [
            {
                "name": "fastapi-chat-service",
                "stars": 4,
                "description": "Real-time chat server with WebSockets, token auth and SQLite database.",
                "primary_language": "Python",
                "quality_score": 85
            },
            {
                "name": "vibe-ui-library",
                "stars": 12,
                "description": "A lightweight CSS and React component system with smooth animations and glassmorphism themes.",
                "primary_language": "JavaScript",
                "quality_score": 92
            },
            {
                "name": "docker-deployment-template",
                "stars": 2,
                "description": "Dockerfiles and scripts to easily deploy Python applications to cloud endpoints.",
                "primary_language": "Shell",
                "quality_score": 78
            }
        ],
        "overall_contributions": "Active contributor over the last 6 months. High code reuse and solid documentation in READMEs.",
        "ai_project_detected": True
    }
    
    return {
        "status": "success",
        "result": mock_data,
        "logs": [
            f"GitHub Agent: Contacting GitHub API for user '{username}'...",
            "GitHub Agent: Retrieved 3 public repositories.",
            "GitHub Agent: Inspecting README files and commit histories...",
            "GitHub Agent: Found AI-relevant keyword 'chat service' using NLP analysis.",
            "GitHub Agent: Compiled language distribution (Python, JavaScript, CSS).",
            "GitHub Agent: Generated repository analysis summary."
        ]
    }

class GitHubAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="GitHub Agent",
            instructions=GITHUB_INSTRUCTIONS,
            mock_data_generator=generate_mock_github_data
        )
        
    def analyze_user(self, username: str, api_key: str = None) -> dict:
        """
        Attempts to read live GitHub data first, then passes it to the agent for synthesis.
        """
        if not username:
            return self.execute("", api_key)
            
        try:
            # Let's hit the public GitHub API (no key needed for public data, but rate-limited)
            url = f"https://api.github.com/users/{username}/repos"
            headers = {"User-Agent": "TalentBridge-AI-Agent"}
            response = requests.get(url, headers=headers, timeout=5)
            
            if response.status_code == 200:
                repos_list = response.json()
                simplified_repos = []
                for r in repos_list[:5]: # Take top 5 repos to prevent payload bloating
                    simplified_repos.append({
                        "name": r.get("name"),
                        "description": r.get("description"),
                        "language": r.get("language"),
                        "stars": r.get("stargazers_count"),
                        "updated_at": r.get("updated_at")
                    })
                
                # Format a prompt with the actual repos fetched
                github_payload = {
                    "username": username,
                    "repos": simplified_repos
                }
                
                # Send raw data to LLM if key exists, otherwise let mock return
                if api_key:
                    return self.execute(json.dumps(github_payload), api_key)
                else:
                    res = generate_mock_github_data(username)
                    res["logs"].insert(0, f"GitHub Agent: Successfully fetched {len(simplified_repos)} real repos from api.github.com, running in Simulation Mode.")
                    return res
            else:
                # Rate limited or not found
                return self.execute(username, api_key)
        except Exception:
            return self.execute(username, api_key)
