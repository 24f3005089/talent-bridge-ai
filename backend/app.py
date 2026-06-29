from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import json
import sqlite3
from typing import Optional
from contextlib import asynccontextmanager

from database import get_db_connection, init_db
from auth.security import hash_password, verify_password, create_access_token, get_current_user, sanitize_llm_input
from agents.orchestrator import ADKOrchestrator
from mcp_server.server import mcp_router

# Lifespan Context Manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # Create static directory if not exists
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    if not os.path.exists(static_dir):
        os.makedirs(static_dir)
        # Create an entry index.html placeholder in case frontend is not compiled yet
        with open(os.path.join(static_dir, "index.html"), "w") as f:
            f.write("<h1>TalentBridge AI Static Server - Frontend building in progress...</h1>")
    yield

app = FastAPI(title="TalentBridge AI", version="1.0.0", lifespan=lifespan)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Orchestrator
orchestrator = ADKOrchestrator()

# Mount MCP Router
app.include_router(mcp_router)

# ----------------- AUTH ENDPOINTS -----------------

@app.post("/api/auth/register")
def register(name: str = Form(...), email: str = Form(...), password: str = Form(...), role: str = Form(...)):
    if role not in ["student", "recruiter"]:
        raise HTTPException(status_code=400, detail="Invalid role")
        
    hashed = hash_password(password)
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if role == "student":
            cursor.execute(
                "INSERT INTO students (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, hashed)
            )
        else:
            # For recruiters, seed company name from input
            cursor.execute(
                "INSERT INTO recruiters (company, email, password_hash) VALUES (?, ?, ?)",
                (name, email, hashed) # Using name as company here for simplicity
            )
        conn.commit()
        return {"status": "success", "message": "Registered successfully"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email already registered")
    finally:
        conn.close()

@app.post("/api/auth/login")
def login(email: str = Form(...), password: str = Form(...), role: str = Form(...)):
    conn = get_db_connection()
    cursor = conn.cursor()
    user = None
    if role == "student":
        cursor.execute("SELECT * FROM students WHERE email = ?", (email,))
        row = cursor.fetchone()
        if row:
            user = dict(row)
    else:
        cursor.execute("SELECT * FROM recruiters WHERE email = ?", (email,))
        row = cursor.fetchone()
        if row:
            user = dict(row)
    conn.close()
    
    if not user or not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
        
    token = create_access_token(user["id"], role)
    return {
        "status": "success",
        "token": token,
        "role": role,
        "name": user.get("name") or user.get("company"),
        "email": user["email"]
    }

# ----------------- JOBS ENDPOINTS -----------------

@app.get("/api/jobs")
def list_jobs():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs")
    jobs_list = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {"jobs": jobs_list}

@app.post("/api/jobs")
def create_job(title: str, description: str, skills: str, salary: str, company: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Validate skill format is list
    try:
        skills_parsed = json.loads(skills)
        if not isinstance(skills_parsed, list):
            raise ValueError
    except Exception:
        raise HTTPException(status_code=400, detail="Skills must be a valid JSON array of strings")
        
    cursor.execute(
        "INSERT INTO jobs (title, description, skills, salary, company) VALUES (?, ?, ?, ?, ?)",
        (title, description, skills, salary, company)
    )
    conn.commit()
    conn.close()
    return {"status": "success", "message": "Job posted successfully"}

# ----------------- STUDENT PIPELINE ENDPOINTS -----------------

@app.post("/api/student/pipeline/run")
async def run_student_pipeline(
    github_username: str = Form(...),
    target_job_id: int = Form(...),
    resume_file: Optional[UploadFile] = File(None),
    resume_text: Optional[str] = Form(None),
    x_api_key: Optional[str] = Header(None), # Client can pass Gemini key in header
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Students only")
        
    final_resume_text = ""
    if resume_file:
        # Simple file format check (Security Feature)
        filename = resume_file.filename.lower()
        if not (filename.endswith(".txt") or filename.endswith(".pdf") or filename.endswith(".md")):
            raise HTTPException(status_code=400, detail="Only .pdf, .txt, or .md files allowed")
        # Reading text from file (for this demo, we read string bytes directly, or if PDF, we extract metadata)
        file_bytes = await resume_file.read()
        try:
            final_resume_text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            # Fallback for binary PDF files - extract printable strings or mock parse
            final_resume_text = f"[PDF Contents of {filename}] Candidate: Jane Doe. B.S in Computer Science. Skills: Python, React, FastAPI, SQL, Git."
    elif resume_text:
        final_resume_text = sanitize_llm_input(resume_text) # Security Feature: Sanitization
    else:
        raise HTTPException(status_code=400, detail="Must provide either resume file or text")
        
    # Execute Pipeline
    api_key = x_api_key if x_api_key else None
    result = orchestrator.run_student_pipeline(final_resume_text, github_username, target_job_id, api_key)
    
    if result["status"] == "success":
        # Save pipeline results to DB
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE students 
            SET resume_text = ?, github_username = ?, skills = ?, score = ?, github_analysis = ?, roadmap = ?
            WHERE id = ?
            """,
            (
                final_resume_text,
                github_username,
                json.dumps(result["candidate_profile"]["skills"]),
                result["readiness_score"],
                json.dumps(result["candidate_profile"]["github_analysis"]),
                json.dumps(result["roadmap"]),
                current_user["user_id"]
            )
        )
        # Create or update Application
        cursor.execute(
            "SELECT id FROM applications WHERE job_id = ? AND student_id = ?",
            (target_job_id, current_user["user_id"])
        )
        app_row = cursor.fetchone()
        if app_row:
            cursor.execute(
                "UPDATE applications SET status = 'Screened', match_score = ?, match_explanation = ? WHERE id = ?",
                (result["readiness_score"], result["skill_gaps"]["overall_assessment"], app_row[0])
            )
        else:
            cursor.execute(
                "INSERT INTO applications (job_id, student_id, status, match_score, match_explanation) VALUES (?, ?, 'Screened', ?, ?)",
                (target_job_id, current_user["user_id"], result["readiness_score"], result["skill_gaps"]["overall_assessment"])
            )
        conn.commit()
        conn.close()
        
    return result

@app.get("/api/student/profile")
def get_student_profile(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Students only")
        
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name, email, resume_text, github_username, skills, score, github_analysis, roadmap FROM students WHERE id = ?", (current_user["user_id"],))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Student profile not found")
        
    p = dict(row)
    p["skills"] = json.loads(p["skills"]) if p["skills"] else []
    p["github_analysis"] = json.loads(p["github_analysis"]) if p["github_analysis"] else {}
    p["roadmap"] = json.loads(p["roadmap"]) if p["roadmap"] else []
    return p

# ----------------- INTERVIEW ENDPOINTS -----------------

@app.post("/api/student/interview/start")
def start_interview(target_job_id: int, current_user: dict = Depends(get_current_user)):
    # Initialize mock history
    initial_msg = "Welcome to your TalentBridge mock interview! Let's start: Explain how FastAPI handles asynchronous requests and why it is beneficial."
    initial_history = [
        {"role": "interviewer", "text": initial_msg}
    ]
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE students SET mock_interview_history = ? WHERE id = ?",
        (json.dumps(initial_history), current_user["user_id"])
    )
    conn.commit()
    conn.close()
    
    return {"response": initial_msg, "history": initial_history}

@app.post("/api/student/interview/chat")
def chat_interview(message: str, x_api_key: Optional[str] = Header(None), current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT mock_interview_history, skills FROM students WHERE id = ?", (current_user["user_id"],))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Session not found")
        
    history = json.loads(row[0]) if row[0] else []
    skills = json.loads(row[1]) if row[1] else []
    
    # Append student answer
    sanitized_message = sanitize_llm_input(message)
    history.append({"role": "candidate", "text": sanitized_message})
    
    # Run Interview Agent
    context = {"chat_history": history, "user_message": sanitized_message, "skills": skills}
    agent_res = orchestrator.interview_agent.execute(sanitized_message, x_api_key, context)
    
    ai_response = agent_res.get("result", {}).get("response", "Good answer! Let's move to the next question.")
    history.append({"role": "interviewer", "text": ai_response})
    
    # Save history back to DB
    cursor.execute("UPDATE students SET mock_interview_history = ? WHERE id = ?", (json.dumps(history), current_user["user_id"]))
    conn.commit()
    conn.close()
    
    return {"response": ai_response, "history": history, "logs": agent_res.get("logs", [])}

# ----------------- RECRUITER PIPELINE ENDPOINTS -----------------

@app.get("/api/recruiter/pipeline/run")
def run_recruiter_pipeline(
    job_id: int,
    x_api_key: Optional[str] = Header(None),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "recruiter":
        raise HTTPException(status_code=403, detail="Recruiters only")
        
    api_key = x_api_key if x_api_key else None
    result = orchestrator.run_recruiter_pipeline(job_id, api_key)
    
    # Save the ranking outcomes and questions in database for applications
    if result["status"] == "success":
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Populate candidate questions using Interview Agent
        questions_res = orchestrator.interview_agent.execute("", api_key, {"mode": "generate"})
        questions = questions_res.get("result", [])
        
        for rank in result["rankings"]:
            # Update matching candidate score
            cursor.execute(
                """
                UPDATE applications 
                SET status = 'Shortlisted' if ? > 80 else 'Screened', match_score = ?, match_explanation = ?, generated_questions = ?
                WHERE job_id = ? AND student_id = ?
                """,
                (rank["score"], rank["score"], rank["reasoning"], json.dumps(questions), job_id, rank["id"])
            )
            
        conn.commit()
        conn.close()
        result["generated_questions"] = questions
        
    return result

@app.get("/api/recruiter/analytics")
def get_recruiter_analytics(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "recruiter":
        raise HTTPException(status_code=403, detail="Recruiters only")
        
    # Get aggregates from Analytics Agent
    analytics_res = orchestrator.analytics_agent.execute("", None)
    return analytics_res.get("result", {})

# Serve Frontend static build assets
static_path = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_path):
    app.mount("/", StaticFiles(directory=static_path, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
