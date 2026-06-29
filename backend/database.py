import sqlite3
import json
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), "talentbridge.db")

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Create Students Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        resume_text TEXT,
        github_username TEXT,
        skills TEXT, -- JSON array of strings
        score INTEGER DEFAULT 0,
        github_analysis TEXT, -- JSON object
        roadmap TEXT, -- JSON array of weekly plans
        mock_interview_history TEXT -- JSON array of conversations
    )
    """)
    
    # 2. Create Recruiters Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS recruiters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    )
    """)
    
    # 3. Create Jobs Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        skills TEXT NOT NULL, -- JSON array of strings
        salary TEXT,
        company TEXT NOT NULL
    )
    """)
    
    # 4. Create Applications Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'Applied', -- 'Applied', 'Screened', 'Shortlisted', 'Interviewing', 'Rejected'
        match_score INTEGER DEFAULT 0,
        match_explanation TEXT,
        generated_questions TEXT, -- JSON array of questions
        FOREIGN KEY(job_id) REFERENCES jobs(id),
        FOREIGN KEY(student_id) REFERENCES students(id)
    )
    """)
    
    conn.commit()
    
    # Seed Initial Recruiters and Jobs if database is empty
    cursor.execute("SELECT COUNT(*) FROM recruiters")
    if cursor.fetchone()[0] == 0:
        # Simple plain text password hashing mock for seed (actual hash: "password")
        # In reality, bcrypt/argon2 would be used, which we implement in auth.py
        cursor.execute(
            "INSERT INTO recruiters (company, email, password_hash) VALUES (?, ?, ?)",
            ("Google", "google@hiring.com", "$2b$12$EixZaYVK1fsYi1FnJw8N1e.A5eNn3zZ/c.T7N0.s5gC87lK4T6E8q") # mock hashed "password"
        )
        cursor.execute(
            "INSERT INTO recruiters (company, email, password_hash) VALUES (?, ?, ?)",
            ("Meta", "meta@hiring.com", "$2b$12$EixZaYVK1fsYi1FnJw8N1e.A5eNn3zZ/c.T7N0.s5gC87lK4T6E8q")
        )
        cursor.execute(
            "INSERT INTO recruiters (company, email, password_hash) VALUES (?, ?, ?)",
            ("VibeTech", "vibetech@hiring.com", "$2b$12$EixZaYVK1fsYi1FnJw8N1e.A5eNn3zZ/c.T7N0.s5gC87lK4T6E8q")
        )
        
    cursor.execute("SELECT COUNT(*) FROM jobs")
    if cursor.fetchone()[0] == 0:
        jobs_seed = [
            (
                "Full Stack Developer",
                "Join Google to build next-generation web applications. You will work on collaborative features, premium layouts, and optimize browser latency. Requirements: Python, React, FastAPI, Git, and Docker. Experience with SQL and database design is a plus.",
                json.dumps(["Python", "React", "FastAPI", "Git", "Docker", "SQL"]),
                "$120,000 - $150,000",
                "Google"
            ),
            (
                "AI/ML Engineer",
                "At Meta, we are pushing the boundaries of what is possible with AI agents. You will work with large language models, agent frameworks like ADK, and custom tool integration. Requirements: Python, Gemini API, ChromaDB, PyTorch, and Docker. Experience building Agentic workflows is highly desired.",
                json.dumps(["Python", "Gemini API", "ChromaDB", "PyTorch", "Docker", "Agentic Systems"]),
                "$140,000 - $180,000",
                "Meta"
            ),
            (
                "Junior Backend Engineer",
                "VibeTech is looking for a junior developer eager to build modern APIs and services. You will design database schemas, write clean Python code, and implement WebSockets. Requirements: Python, FastAPI, SQL, Git, and basic Redis.",
                json.dumps(["Python", "FastAPI", "SQL", "Git", "Redis"]),
                "$85,000 - $105,000",
                "VibeTech"
            )
        ]
        cursor.executemany(
            "INSERT INTO jobs (title, description, skills, salary, company) VALUES (?, ?, ?, ?, ?)",
            jobs_seed
        )
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
