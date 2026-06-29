import React, { useState, useEffect } from "react";
import OrchestratorVisualizer from "./OrchestratorVisualizer";

export default function RecruiterDashboard({ config }) {
  const [jobs, setJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState(1);
  
  // Pipeline State
  const [isRanking, setIsRanking] = useState(false);
  const [logs, setLogs] = useState([]);
  const [activeAgent, setActiveAgent] = useState(null);
  const [completedAgents, setCompletedAgents] = useState([]);
  const [results, setResults] = useState(null);
  
  // Analytics
  const [analytics, setAnalytics] = useState(null);

  // New Job Form State
  const [showPostJob, setShowPostJob] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newDesc, setNewDesc] = useState("");
  const [newSkills, setNewSkills] = useState("[\"Python\", \"Docker\"]");
  const [newSalary, setNewSalary] = useState("$110,000");

  useEffect(() => {
    loadJobs();
    loadAnalytics();
  }, []);

  const loadJobs = () => {
    fetch("/api/jobs")
      .then(res => res.json())
      .then(data => {
        setJobs(data.jobs || []);
        if (data.jobs && data.jobs.length > 0 && !selectedJobId) {
          setSelectedJobId(data.jobs[0].id);
        }
      })
      .catch(err => console.error(err));
  };

  const loadAnalytics = () => {
    fetch("/api/recruiter/analytics", {
      headers: {
        "Authorization": `Bearer ${localStorage.getItem("token")}`
      }
    })
      .then(res => res.json())
      .then(data => setAnalytics(data))
      .catch(err => console.error(err));
  };

  const handleRankCandidates = async () => {
    setIsRanking(true);
    setResults(null);
    setLogs(["Orchestrator: Initializing recruiter pipeline..."]);
    setCompletedAgents([]);

    // Visual nodes
    setActiveAgent("resume");
    setLogs(prev => [...prev, "Orchestrator -> Querying and screening all active database applicants..."]);
    await new Promise(r => setTimeout(r, 700));
    setCompletedAgents(["resume"]);

    setActiveAgent("skill_gap");
    setLogs(prev => [...prev, "Orchestrator -> Mapping competency requirements for Job Description..."]);
    await new Promise(r => setTimeout(r, 600));
    setCompletedAgents(["resume", "github", "skill_gap"]);

    setActiveAgent("learning");
    setLogs(prev => [...prev, "Orchestrator -> Initiating Interview Agent for questions synthesis..."]);
    await new Promise(r => setTimeout(r, 600));
    setCompletedAgents(["resume", "github", "skill_gap", "learning"]);

    setActiveAgent("job");
    setLogs(prev => [...prev, "Orchestrator -> Triggering Recruiter Agent ranking pipeline..."]);
    await new Promise(r => setTimeout(r, 700));
    setCompletedAgents(["resume", "github", "skill_gap", "learning", "job"]);

    try {
      const headers = {
        "Authorization": `Bearer ${localStorage.getItem("token")}`
      };
      if (config.apiKey) {
        headers["X-API-Key"] = config.apiKey;
      }

      const res = await fetch(`/api/recruiter/pipeline/run?job_id=${selectedJobId}`, {
        headers
      });
      const data = await res.json();
      if (data.status === "success") {
        setResults(data);
        setLogs(data.logs || []);
        setActiveAgent(null);
        // Refresh analytics as status might have updated
        loadAnalytics();
      } else {
        setLogs(prev => [...prev, `❌ Error: ${data.error}`]);
        setActiveAgent(null);
      }
    } catch (err) {
      setLogs(prev => [...prev, `❌ Error: ${err.message}`]);
      setActiveAgent(null);
    } finally {
      setIsRanking(false);
    }
  };

  const handlePostJob = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`/api/jobs?title=${encodeURIComponent(newTitle)}&description=${encodeURIComponent(newDesc)}&skills=${encodeURIComponent(newSkills)}&salary=${encodeURIComponent(newSalary)}&company=Google`, {
        method: "POST"
      });
      if (res.ok) {
        alert("Job opening posted successfully!");
        setShowPostJob(false);
        loadJobs();
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "30px" }}>
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h1 style={{ fontSize: "2.2rem" }}>Recruiter Dashboard</h1>
          <p style={{ color: "var(--text-secondary)", marginTop: "6px" }}>
            Review candidates, evaluate skill matrices, and analyze hiring pipelines.
          </p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowPostJob(!showPostJob)}>
          {showPostJob ? "Cancel" : "Post New Job"}
        </button>
      </div>

      {/* Post Job Overlay Form */}
      {showPostJob && (
        <div className="glass-panel" style={{ padding: "25px" }}>
          <h3 style={{ marginBottom: "15px", fontSize: "1.2rem" }}>Post a New Job Opportunity</h3>
          <form onSubmit={handlePostJob} style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px" }}>
            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              <label>Job Title</label>
              <input type="text" className="input-field" placeholder="AI Engineer" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} required />
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              <label>Salary Range</label>
              <input type="text" className="input-field" placeholder="$120k - $140k" value={newSalary} onChange={(e) => setNewSalary(e.target.value)} required />
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: "6px", gridColumn: "span 2" }}>
              <label>Required Skills (JSON array format)</label>
              <input type="text" className="input-field" value={newSkills} onChange={(e) => setNewSkills(e.target.value)} required />
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: "6px", gridColumn: "span 2" }}>
              <label>Job Description</label>
              <textarea className="input-field" rows={3} value={newDesc} onChange={(e) => setNewDesc(e.target.value)} required />
            </div>
            <button type="submit" className="btn btn-primary" style={{ gridColumn: "span 2", justifyContent: "center" }}>Post Opening</button>
          </form>
        </div>
      )}

      {/* Job opening selector & trigger */}
      <div className="glass-panel" style={{ padding: "20px", display: "flex", alignItems: "center", justifyItems: "center", gap: "20px", flexWrap: "wrap" }}>
        <div style={{ display: "flex", flexDirection: "column", gap: "4px", flex: 1 }}>
          <label style={{ fontSize: "0.85rem", color: "var(--text-secondary)" }}>Choose Job Opening to evaluate</label>
          <select 
            className="input-field"
            value={selectedJobId}
            onChange={(e) => setSelectedJobId(Number(e.target.value))}
          >
            {jobs.map(j => (
              <option key={j.id} value={j.id}>{j.title} ({j.company})</option>
            ))}
          </select>
        </div>
        <button 
          onClick={handleRankCandidates} 
          className="btn btn-primary" 
          disabled={isRanking}
          style={{ height: "45px", marginTop: "20px" }}
        >
          {isRanking ? "Evaluating Profiles..." : "Assess & Rank Applicants"}
        </button>
      </div>

      {/* Orchestrator Logs Visualizer */}
      <OrchestratorVisualizer 
        logs={logs} 
        activeAgent={activeAgent} 
        completedAgents={completedAgents} 
      />

      {/* Candidates rankings results */}
      {results && (
        <div className="glass-panel" style={{ padding: "25px" }}>
          <h2 style={{ fontSize: "1.3rem", color: "var(--accent-purple)", marginBottom: "20px" }}>
            Candidate Suitability Leaderboard
          </h2>
          <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
            {results.rankings && results.rankings.map((cand, idx) => (
              <div key={idx} style={{
                background: "rgba(255,255,255,0.02)",
                padding: "20px",
                borderRadius: "12px",
                border: "1px solid rgba(255,255,255,0.05)",
                display: "grid",
                gridTemplateColumns: "1fr 100px",
                gap: "20px"
              }}>
                <div>
                  <h3 style={{ fontSize: "1.1rem", display: "flex", gap: "10px", alignItems: "center" }}>
                    <span>{cand.name}</span>
                    <span style={{ fontSize: "0.75rem", background: "rgba(16,185,129,0.15)", color: "var(--accent-emerald)", padding: "2px 6px", borderRadius: "4px" }}>
                      Rank #{idx + 1}
                    </span>
                  </h3>
                  <p style={{ color: "var(--text-secondary)", fontSize: "0.88rem", marginTop: "8px", lineHeight: "1.4" }}>
                    {cand.reasoning}
                  </p>
                  
                  {/* AI Generated Questions */}
                  {results.generated_questions && (
                    <div style={{ marginTop: "15px" }}>
                      <h4 style={{ fontSize: "0.85rem", color: "var(--accent-cyan)", marginBottom: "6px" }}>AI Generated Assessment Prompts:</h4>
                      <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "0.8rem", color: "var(--text-secondary)", display: "flex", flexDirection: "column", gap: "4px" }}>
                        {results.generated_questions.slice(0, 2).map((q, qIdx) => (
                          <li key={qIdx}><strong>{q.type}:</strong> {q.question}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
                
                {/* Ranking Score */}
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", borderLeft: "1px solid rgba(255,255,255,0.05)" }}>
                  <span style={{ fontSize: "2rem", fontWeight: 800, color: cand.score > 80 ? "var(--accent-emerald)" : cand.score > 60 ? "var(--accent-cyan)" : "var(--accent-rose)" }}>
                    {cand.score}
                  </span>
                  <span style={{ fontSize: "0.7rem", color: "var(--text-secondary)", marginTop: "2px" }}>Suitability</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Analytics Dashboard section */}
      {analytics && (
        <div style={{ display: "grid", gridTemplateColumns: "1.2fr 0.8fr", gap: "30px" }}>
          
          {/* Funnel & Metrics */}
          <div className="glass-panel" style={{ padding: "25px" }}>
            <h2 style={{ fontSize: "1.3rem", color: "var(--accent-cyan)", marginBottom: "20px" }}>
              Recruitment Funnel Summary
            </h2>
            
            {/* Horizontal Funnel display */}
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "10px", margin: "15px 0" }}>
              {Object.entries(analytics.hiring_funnel).map(([stage, count]) => (
                <div key={stage} style={{ 
                  flex: 1, 
                  background: "rgba(255,255,255,0.03)", 
                  padding: "10px", 
                  borderRadius: "8px", 
                  textAlign: "center",
                  border: "1px solid rgba(255,255,255,0.05)"
                }}>
                  <div style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--accent-purple)" }}>{count}</div>
                  <div style={{ fontSize: "0.7rem", color: "var(--text-secondary)", textTransform: "uppercase", marginTop: "2px" }}>{stage}</div>
                </div>
              ))}
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "16px", marginTop: "25px" }}>
              <div style={{ background: "rgba(255,255,255,0.02)", padding: "15px", borderRadius: "10px", border: "1px solid rgba(255,255,255,0.04)" }}>
                <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>Average Applicant Score</span>
                <h4 style={{ fontSize: "1.8rem", marginTop: "5px", color: "var(--accent-emerald)" }}>{analytics.average_score}%</h4>
              </div>
              <div style={{ background: "rgba(255,255,255,0.02)", padding: "15px", borderRadius: "10px", border: "1px solid rgba(255,255,255,0.04)" }}>
                <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>Average Time-to-Hire</span>
                <h4 style={{ fontSize: "1.8rem", marginTop: "5px", color: "var(--accent-cyan)" }}>{analytics.time_to_hire_days} Days</h4>
              </div>
            </div>
          </div>

          {/* Skill Distribution chart */}
          <div className="glass-panel" style={{ padding: "25px", display: "flex", flexDirection: "column", gap: "15px" }}>
            <h2 style={{ fontSize: "1.2rem", color: "var(--accent-purple)" }}>
              Applicant Skill Frequencies
            </h2>
            <div style={{ display: "flex", flexDirection: "column", gap: "8px", flex: 1, justifyContent: "center" }}>
              {analytics.skill_distribution.map((item, idx) => (
                <div key={idx} style={{ display: "flex", flexDirection: "column", gap: "4px" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem" }}>
                    <span>{item.skill}</span>
                    <span style={{ fontWeight: 600 }}>{item.count} Candidates</span>
                  </div>
                  {/* Skill Frequency bar */}
                  <div style={{ height: "6px", width: "100%", background: "rgba(255,255,255,0.05)", borderRadius: "3px" }}>
                    <div style={{ 
                      height: "100%", 
                      width: `${(item.count / 45) * 100}%`, 
                      background: "linear-gradient(to right, var(--accent-purple), var(--accent-cyan))",
                      borderRadius: "3px"
                    }}/>
                  </div>
                </div>
              ))}
            </div>
          </div>

        </div>
      )}
    </div>
  );
}
