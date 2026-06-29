# verification script for TalentBridge AI Backend
import os
import sys
import json
import sqlite3

# Adjust path to import backend modules
sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))

from database import init_db, get_db_connection
from auth.security import hash_password, verify_password, create_access_token, decode_access_token
from agents.orchestrator import ADKOrchestrator
from mcp_server.server import TOOLS

def run_tests():
    print("=========================================")
    print("TalentBridge AI - Automated Verification")
    print("=========================================\n")
    
    # 1. Test Database Initialization & Seeds
    print("[Test 1/5] Initializing database and testing schemas...")
    try:
        init_db()
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM jobs")
        job_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM recruiters")
        rec_count = cursor.fetchone()[0]
        
        print(" [OK] Database initialized successfully.")
        print(f" [OK] Found {job_count} seeded jobs in database.")
        print(f" [OK] Found {rec_count} seeded recruiters in database.")
        conn.close()
    except Exception as e:
        print(f" [FAIL] Database verification failed: {str(e)}")
        return False
        
    # 2. Test Security & Signed Token Generation
    print("\n[Test 2/5] Verifying security and signature schemas...")
    try:
        pw = "mysecretpassword123"
        hashed = hash_password(pw)
        assert verify_password(pw, hashed), "Password verification failed"
        assert not verify_password("wrongpw", hashed), "Invalid password accepted"
        
        # Test custom secure tokens
        user_id = 99
        role = "student"
        token = create_access_token(user_id, role)
        decoded = decode_access_token(token)
        
        assert decoded is not None, "Token decoding failed"
        assert decoded["user_id"] == user_id, "User ID mismatch in token"
        assert decoded["role"] == role, "Role mismatch in token"
        
        print(" [OK] PBKDF2 hashing works correctly.")
        print(" [OK] Custom signed tokens generated and verified successfully.")
    except Exception as e:
        print(f" [FAIL] Security checks failed: {str(e)}")
        return False

    # 3. Test MCP Server Tools Compliance
    print("\n[Test 3/5] Verifying MCP (Model Context Protocol) tool schema...")
    try:
        assert len(TOOLS) == 4, "Incorrect number of MCP tools"
        tool_names = [t.name for t in TOOLS]
        expected_tools = ["github_tool", "google_search_tool", "course_tool", "calendar_tool"]
        for et in expected_tools:
            assert et in tool_names, f"Missing expected tool: {et}"
            
        print(f" [OK] Verified compliance of {len(TOOLS)} MCP tool definitions.")
        print(f" [OK] Exposed Tools: {', '.join(tool_names)}")
    except Exception as e:
        print(f" [FAIL] MCP validation failed: {str(e)}")
        return False

    # 4. Test Student Pipeline Orchestration
    print("\n[Test 4/5] Executing ADK Orchestrator Student Pipeline...")
    try:
        orchestrator = ADKOrchestrator()
        resume_text = "Jane Doe. BS CS. Experience with Python, React and FastAPI."
        github = "janedoe"
        target_job_id = 1
        
        res = orchestrator.run_student_pipeline(resume_text, github, target_job_id, api_key=None)
        
        assert res["status"] == "success", "Pipeline execution failed"
        assert "candidate_profile" in res, "Missing candidate profile"
        assert "roadmap" in res, "Missing roadmap"
        assert "readiness_score" in res, "Missing suitability rating"
        assert len(res["logs"]) > 0, "No orchestrator logs generated"
        
        print(" [OK] Pipeline successfully completed.")
        print(f" [OK] Candidate Readiness Score: {res['readiness_score']}%")
        print(f" [OK] Extracted {len(res['candidate_profile'].get('skills', []))} skills.")
        print(f" [OK] Created roadmap with {len(res['roadmap'])} learning checkpoints.")
    except Exception as e:
        print(f" [FAIL] Student Pipeline verification failed: {str(e)}")
        return False

    # 5. Test Recruiter Pipeline Ranking
    print("\n[Test 5/5] Executing ADK Orchestrator Recruiter Pipeline...")
    try:
        orchestrator = ADKOrchestrator()
        res = orchestrator.run_recruiter_pipeline(job_id=1, api_key=None)
        
        assert res["status"] == "success", "Recruiter Pipeline failed"
        assert "rankings" in res, "Missing candidate rankings"
        assert "analytics" in res, "Missing funnel analytics"
        
        print(" [OK] Recruiter Candidate ranking completed successfully.")
        print(f" [OK] Ranked {len(res['rankings'])} applicants.")
        print(f" [OK] Retrieved pipeline analytics funnel values.")
    except Exception as e:
        print(f" [FAIL] Recruiter pipeline failed: {str(e)}")
        return False

    print("\n=========================================")
    print(" ALL TESTS PASSED SUCCESSFULLY!")
    print("=========================================")
    return True

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
