from agents.resume_agent import ResumeAgent
from agents.github_agent import GitHubAgent
from agents.job_agent import JobAgent
from agents.skill_gap_agent import SkillGapAgent
from agents.learning_agent import LearningAgent
from agents.recruiter_agent import RecruiterAgent
from agents.interview_agent import InterviewAgent
from agents.analytics_agent import AnalyticsAgent
import time
import json

class ADKOrchestrator:
    def __init__(self):
        # Instantiate all sub-agents in the ecosystem
        self.resume_agent = ResumeAgent()
        self.github_agent = GitHubAgent()
        self.job_agent = JobAgent()
        self.skill_gap_agent = SkillGapAgent()
        self.learning_agent = LearningAgent()
        self.recruiter_agent = RecruiterAgent()
        self.interview_agent = InterviewAgent()
        self.analytics_agent = AnalyticsAgent()

    def run_student_pipeline(self, resume_text: str, github_username: str, target_job_id: int, api_key: str = None) -> dict:
        """
        Coordinates the Student Career readiness pipeline.
        Runs: Resume Agent -> GitHub Agent -> Skill Gap Agent -> Learning Agent -> Job Agent
        """
        logs = ["Orchestrator: Initializing Student Career Readiness Pipeline..."]
        start_time = time.time()
        
        # 1. Execute Resume Agent
        logs.append("Orchestrator -> Delegating to Resume Agent...")
        resume_res = self.resume_agent.execute(resume_text, api_key)
        logs.extend(resume_res.get("logs", []))
        if resume_res.get("status") == "error":
            return {"status": "error", "logs": logs, "error": "Resume Agent failed"}
        candidate_profile = resume_res["result"]
        
        # 2. Execute GitHub Agent
        logs.append("Orchestrator -> Delegating to GitHub Agent...")
        github_res = self.github_agent.analyze_user(github_username, api_key)
        logs.extend(github_res.get("logs", []))
        github_profile = github_res.get("result", {})
        
        # Combine profiles
        combined_skills = list(set(candidate_profile.get("skills", []) + list(github_profile.get("language_distribution", {}).keys())))
        candidate_profile["skills"] = combined_skills
        candidate_profile["github_analysis"] = github_profile
        
        # 3. Fetch target job details for Skill Gap matching
        from database import get_db_connection
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM jobs WHERE id = ?", (target_job_id,))
        job_row = cursor.fetchone()
        conn.close()
        
        job_data = dict(job_row) if job_row else {
            "id": 1,
            "title": "Full Stack Developer",
            "description": "Python, React, FastAPI, Docker, SQL",
            "skills": json.dumps(["Python", "React", "FastAPI", "Docker", "SQL"])
        }
        
        # 4. Execute Skill Gap Agent
        logs.append(f"Orchestrator -> Delegating to Skill Gap Agent (Comparing with Job: {job_data.get('title')})...")
        context = {"job": job_data, "student": candidate_profile}
        skill_gap_res = self.skill_gap_agent.execute(json.dumps(context), api_key, context)
        logs.extend(skill_gap_res.get("logs", []))
        gap_profile = skill_gap_res.get("result", {})
        
        # 5. Execute Learning Agent
        logs.append("Orchestrator -> Delegating to Learning Agent...")
        roadmap_res = self.learning_agent.execute(json.dumps(gap_profile.get("missing_skills", [])), api_key, context)
        logs.extend(roadmap_res.get("logs", []))
        learning_roadmap = roadmap_res.get("result", [])
        
        # 6. Execute Job Agent (Find other matches)
        logs.append("Orchestrator -> Delegating to Job Agent...")
        job_res = self.job_agent.execute(json.dumps(candidate_profile), api_key, context)
        logs.extend(job_res.get("logs", []))
        job_matches = job_res.get("result", [])
        
        # Calculate overall readiness score based on skill match
        target_skills = json.loads(job_data["skills"])
        overlap_skills = set(candidate_profile["skills"]).intersection(set(target_skills))
        readiness_score = int((len(overlap_skills) / max(len(target_skills), 1)) * 100)
        
        duration = round(time.time() - start_time, 2)
        logs.append(f"Orchestrator: Student Career readiness pipeline completed in {duration} seconds.")
        
        return {
            "status": "success",
            "candidate_profile": candidate_profile,
            "skill_gaps": gap_profile,
            "roadmap": learning_roadmap,
            "job_matches": job_matches,
            "readiness_score": readiness_score,
            "logs": logs
        }

    def run_recruiter_pipeline(self, job_id: int, api_key: str = None) -> dict:
        """
        Coordinates the Recruiter Candidate Ranking pipeline.
        Runs: Recruiter Agent (rank candidates) -> Analytics Agent (aggregate pipeline status)
        """
        logs = ["Orchestrator: Initializing Recruiter Candidate Ranking Pipeline..."]
        start_time = time.time()
        
        # Fetch job description
        from database import get_db_connection
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
        job_row = cursor.fetchone()
        conn.close()
        
        if not job_row:
            return {"status": "error", "logs": logs, "error": f"Job ID {job_id} not found"}
            
        job_data = dict(job_row)
        
        # 1. Execute Recruiter Agent
        logs.append(f"Orchestrator -> Delegating to Recruiter Agent (Ranking candidates for: {job_data['title']})...")
        recruiter_res = self.recruiter_agent.execute(json.dumps(job_data), api_key, {"job": job_data})
        logs.extend(recruiter_res.get("logs", []))
        rankings = recruiter_res.get("result", [])
        
        # 2. Execute Analytics Agent
        logs.append("Orchestrator -> Delegating to Analytics Agent...")
        analytics_res = self.analytics_agent.execute("", api_key)
        logs.extend(analytics_res.get("logs", []))
        analytics = analytics_res.get("result", {})
        
        duration = round(time.time() - start_time, 2)
        logs.append(f"Orchestrator: Recruiter Pipeline completed in {duration} seconds.")
        
        return {
            "status": "success",
            "rankings": rankings,
            "analytics": analytics,
            "logs": logs
        }
