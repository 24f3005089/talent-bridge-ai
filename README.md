# TalentBridge AI - AI-Powered Hiring Intelligence Platform

> **Kaggle AI Agents Capstone Project: Agents for Business Track**

TalentBridge AI is a complete, multi-agent hiring ecosystem designed to help students become job-ready while helping companies identify and screen the right talent faster. Rather than a basic resume keyword-matcher, TalentBridge AI leverages cooperating, specialized AI agents to analyze coding portfolios, identify technical skill gaps, construct custom roadmaps, run mock interviews, and rank candidates with clear explanatory rationale.

---

## 🏗 High-Level System Architecture

```
                      ┌──────────────────────────┐
                      │    React + Vite Client   │
                      │  Student & Recruiter UI  │
                      └─────────────┬────────────┘
                                    │ HTTP / REST API
                             FastAPI Backend
                                    │
                         Authentication & Security
                                    │
                        ADK Orchestrator Pipeline
                                    │
          ┌──────────┬──────────┬──────────┬──────────┐
          │          │          │          │          │
     Resume Agent  Job Agent  Skill Gap   Learning  Recruiter
          │          │        Agent       Agent     Agent
          └──────────┴──────────┴──────────┴──────────┘
                       Interview Agent
                              │
                       Analytics Agent
                              │
                    MCP Server (Tools Layer)
                              │
  GitHub API │ Google Search Tool │ Course Finder │ Calendar Scheduler
```

---

## 🛠 Core Hackathon Concepts Implemented

To satisfy the capstone requirements, the codebase showcases the following structural implementations:

1. **Multi-Agent Orchestration (ADK Model)**
   - Exposes a base `BaseAgent` structure carrying specialized system instructions.
   - Coordinates execution through the `ADKOrchestrator` to run linear and dynamic multi-agent pipelines (Student and Recruiter flows).
   - Generates step-by-step "thought logs" from each agent, streaming a real-time console log in the UI.

2. **Model Context Protocol (MCP) Server**
   - Implements an HTTP-based MCP server (`backend/mcp_server/server.py`) conforming to the official tool spec.
   - Exposes tools: `github_tool` (profile parser), `google_search_tool` (job crawler), `course_tool` (roadmap builder), and `calendar_tool` (interview booking).

3. **Security Features**
   - **Data Privacy**: Cryptographic password hashing using PBKDF2 (zero-dependency, secure salt).
   - **Access Control**: Role-based access validation (Student vs. Recruiter) via signed access tokens utilizing HMAC-SHA256 signatures.
   - **Prompt Injection Defense**: Input sanitization middleware that intercepts and redacts malicious instruction-override keywords (e.g., "ignore previous instructions") before passing input to LLM agents.

4. **Deployability**
   - A single-stage `Dockerfile` and `docker-compose.yml` to bundle the FastAPI API server and React frontend assets into a single container.

---

## 📋 Multi-Agent Workflow Details

### 1. Student Readiness Workflow
- **Resume Agent**: Reads the resume (PDF/Text) and extracts structured skills, education, projects, and work experience.
- **GitHub Agent**: Connects to the public GitHub API, analyzes repos, detects language distributions, and scans for AI-centric project keywords.
- **Skill Gap Agent**: Evaluates the compiled student profile against the target job description to classify critical vs. secondary missing competencies.
- **Learning Agent**: Resolves missing competencies into a 3-week study roadmap complete with links to MDN, YouTube, and Coursera tutorials.
- **Job Agent**: Calculates Jaccard competency overlap coefficients to suggest other matched roles in the platform database.
- **Interview Agent**: Generates custom interview questions and runs an interactive, multi-turn mock interview simulation in the UI, giving feedback based on response keywords.

### 2. Recruiter Screening Workflow
- **Recruiter Agent**: Parses a company's job requirements, evaluates candidate profiles in the database, ranks applicants, and compiles detailed fit/gap text reasoning.
- **Analytics Agent**: Processes database metrics to construct hiring funnel summaries (Applied, Screened, Shortlisted, Interviewing, Offered), average applicant ratings, and top skill frequencies.

---

## 🔌 API Key Config & Demo Mode

Since no Gemini API key is set in the environment, the application is designed to be fully testable out-of-the-box:
1. **Demo / Simulation Mode**: Employs high-quality, pre-compiled templates to simulate agent reasoning and results instantly with zero network cost.
2. **Live API Mode**: Enabled in the **Configurations** panel. Inputting your Gemini API key switches the orchestrator to fire direct HTTP queries to Google's Gemini models (`gemini-1.5-flash` or `gemini-2.5-flash`).

---

## 🚀 Setup & Execution Instructions

### Option A: Local Run (Fastest Setup)

**1. Prerequisites**
Ensure you have Python 3.12+ and Node.js 18+ installed on your system.

**2. Setup Backend & Install Requirements**
```bash
# Clone the repository and navigate into it
cd talentbridge-ai

# Install Python backend dependencies
python -m pip install -r backend/requirements.txt

# Initialize the SQLite database schema
python backend/database.py
```

**3. Build Frontend Assets**
The frontend utilizes Vite. The build is pre-configured to export directly to the FastAPI static server folder:
```bash
cd frontend
npm install
npm run build
cd ..
```

**4. Start Server**
```bash
python backend/app.py
```
Open your browser and navigate to `http://localhost:8000`.

---

### Option B: Run with Docker Compose

To deploy and run the entire ecosystem using a single command:
```bash
# Build and run container
docker-compose up --build
```
Navigate to `http://localhost:8000`.

---

## 🧪 Verification & Automated Testing

A dedicated test suite `verify_backend.py` is included to validate the database schema, cryptography signature logic, MCP spec, and agent pipeline routing.
```bash
python verify_backend.py
```
