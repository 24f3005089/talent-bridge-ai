from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, List
import requests
import urllib.parse

mcp_router = APIRouter(prefix="/mcp")

# MCP Schema models
class ToolDefinition(BaseModel):
    name: str
    description: str
    inputSchema: Dict[str, Any]

class CallToolRequest(BaseModel):
    name: str
    arguments: Dict[str, Any]

# In-memory mock calendar database
calendar_db = []

# Expose available tools (compliant with MCP Spec)
TOOLS: List[ToolDefinition] = [
    ToolDefinition(
        name="github_tool",
        description="Fetch repository metadata and language profiles from a public GitHub account",
        inputSchema={
            "type": "object",
            "properties": {
                "username": {"type": "string", "description": "The GitHub username to analyze"}
            },
            "required": ["username"]
        }
    ),
    ToolDefinition(
        name="google_search_tool",
        description="Search Google for specific jobs, career roles, or company profiles",
        inputSchema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query, e.g., 'Entry level React developer jobs'"}
            },
            "required": ["query"]
        }
    ),
    ToolDefinition(
        name="course_tool",
        description="Find top learning resources (YouTube, Coursera, documentation) for a given technical skill",
        inputSchema={
            "type": "object",
            "properties": {
                "skill": {"type": "string", "description": "The technical competency to search, e.g., 'Docker'"}
            },
            "required": ["skill"]
        }
    ),
    ToolDefinition(
        name="calendar_tool",
        description="Schedule a mock interview session or recruiter screening meeting",
        inputSchema={
            "type": "object",
            "properties": {
                "candidate_email": {"type": "string", "description": "Email of the student"},
                "date": {"type": "string", "description": "Date of interview (YYYY-MM-DD)"},
                "time_slot": {"type": "string", "description": "Time slot, e.g., '14:00 PM'"}
            },
            "required": ["candidate_email", "date", "time_slot"]
        }
    )
]

@mcp_router.get("/tools")
def list_tools():
    """MCP Protocol Endpoint: Lists all available tools on the server"""
    return {"tools": [t.model_dump() for t in TOOLS]}

@mcp_router.post("/tools/call")
def call_tool(request: CallToolRequest):
    """MCP Protocol Endpoint: Invokes a specific tool by name with arguments"""
    tool_name = request.name
    args = request.arguments
    
    if tool_name == "github_tool":
        username = args.get("username")
        if not username:
            raise HTTPException(status_code=400, detail="Missing required argument: username")
        # Direct call to public GitHub API
        try:
            url = f"https://api.github.com/users/{username}/repos"
            response = requests.get(url, headers={"User-Agent": "TalentBridge-MCP"}, timeout=5)
            if response.status_code == 200:
                repos = response.json()
                simplified = [{"name": r["name"], "language": r["language"]} for r in repos[:3]]
                return {"result": f"Analyzed user {username}. Found repositories: {simplified}", "status": "success"}
            return {"result": f"Could not fetch live repositories for {username}. Simulating profile.", "status": "simulated"}
        except Exception:
            return {"result": f"Error connecting to GitHub. Fallback to mock profile for {username}.", "status": "fallback"}
            
    elif tool_name == "google_search_tool":
        query = args.get("query")
        if not query:
            raise HTTPException(status_code=400, detail="Missing required argument: query")
        # Simple simulated search response pointing to mock jobs
        encoded_query = urllib.parse.quote(query)
        search_url = f"https://www.google.com/search?q={encoded_query}"
        return {
            "result": f"Found matching postings for query '{query}'. Links generated: {search_url}. Seeded 3 postings locally.",
            "status": "success"
        }
        
    elif tool_name == "course_tool":
        skill = args.get("skill")
        if not skill:
            raise HTTPException(status_code=400, detail="Missing required argument: skill")
        # Return structured course links
        courses = [
            {"name": f"{skill} Course for Beginners", "url": f"https://www.youtube.com/results?search_query={skill}+tutorial", "type": "YouTube"},
            {"name": f"Mastering {skill} on Coursera", "url": f"https://www.coursera.org/search?query={skill}", "type": "Coursera"}
        ]
        return {"result": courses, "status": "success"}
        
    elif tool_name == "calendar_tool":
        email = args.get("candidate_email")
        date = args.get("date")
        time_slot = args.get("time_slot")
        
        if not all([email, date, time_slot]):
            raise HTTPException(status_code=400, detail="Missing calendar arguments")
            
        booking = {"candidate_email": email, "date": date, "time_slot": time_slot, "status": "Confirmed"}
        calendar_db.append(booking)
        return {
            "result": f"Interview scheduled for {email} on {date} at {time_slot}. Calendar invite dispatched.",
            "status": "success",
            "booking": booking
        }
        
    else:
        raise HTTPException(status_code=404, detail=f"Tool {tool_name} not found on this MCP server.")
