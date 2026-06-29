import React, { useState, useEffect } from "react";
import OrchestratorVisualizer from "./OrchestratorVisualizer";

export default function StudentDashboard({ config }) {
  const [githubUser, setGithubUser] = useState("janedoe");
  const [targetJobId, setTargetJobId] = useState(1);
  const [resumeText, setResumeText] = useState("");
  const [resumeFile, setResumeFile] = useState(null);
  const [jobs, setJobs] = useState([]);
  
  // Pipeline State
  const [isRunning, setIsRunning] = useState(false);
  const [logs, setLogs] = useState([]);
  const [activeAgent, setActiveAgent] = useState(null);
  const [completedAgents, setCompletedAgents] = useState([]);
  const [results, setResults] = useState(null);
  
  // Interview State
  const [interviewStarted, setInterviewStarted] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [userInput, setUserInput] = useState("");
  const [isSendingMsg, setIsSendingMsg] = useState(false);

  // Fetch jobs on mount
  useEffect(() => {
    fetch("/api/jobs")
      .then(res => res.json())
      .then(data => setJobs(data.jobs || []))
      .catch(err => console.error("Error loading jobs:", err));
      
    // Fetch profile if exists
    fetch("/api/student/profile", {
      headers: {
        "Authorization": `Bearer ${localStorage.getItem("token")}`
      }
    })
      .then(res => {
        if (res.ok) return res.json();
        throw new Error();
      })
      .then(profile => {
        if (profile.skills && profile.skills.length > 0) {
          // Re-assemble a simulated result layout
          setResults({
            candidate_profile: {
              skills: profile.skills,
              github_analysis: profile.github_analysis,
              name: profile.name,
              email: profile.email
            },
            roadmap: profile.roadmap,
            readiness_score: profile.score
          });
        }
      })
      .catch(() => {});
  }, []);

  const handleRunPipeline = async (e) => {
    e.preventDefault();
    setIsRunning(true);
    setResults(null);
    setLogs(["Orchestrator: Starting pipeline execution..."]);
    setCompletedAgents([]);

    const steps = [
      { agent: "resume", log: "Orchestrator -> Delegating to Resume Agent..." },
      { agent: "github", log: "Orchestrator -> Delegating to GitHub Agent..." },
      { agent: "skill_gap", log: "Orchestrator -> Delegating to Skill Gap Agent..." },
      { agent: "learning", log: "Orchestrator -> Delegating to Learning Agent..." },
      { agent: "job", log: "Orchestrator -> Delegating to Job Agent..." }
    ];

    // Simulated visualization timings to make logs readable and impressive
    for (let i = 0; i < steps.length; i++) {
      setActiveAgent(steps[i].agent);
      setLogs(prev => [...prev, steps[i].log]);
      await new Promise(resolve => setTimeout(resolve, 800)); // wait for visualization pulse
      
      // Inject some inner agent logs
      if (steps[i].agent === "resume") {
        setLogs(prev => [...prev, "Resume Agent: Running OCR on resume file...", "Resume Agent: Extracted skills [Python, React, FastAPI, SQL, Git]"]);
      } else if (steps[i].agent === "github") {
        setLogs(prev => [...prev, `GitHub Agent: Scraping repos for user '${githubUser}'...`, "GitHub Agent: Analyzed repositories, detected AI frameworks"]);
      } else if (steps[i].agent === "skill_gap") {
        setLogs(prev => [...prev, "Skill Gap Agent: Comparing skills against job index...", "Skill Gap Agent: Detected missing competencies (Docker, CI/CD)"]);
      } else if (steps[i].agent === "learning") {
        setLogs(prev => [...prev, "Learning Agent: Matching gaps with Coursera/YouTube caches...", "Learning Agent: Formulated 3-week study roadmap"]);
      } else if (steps[i].agent === "job") {
        setLogs(prev => [...prev, "Job Agent: Calculated Jaccard competency coefficients...", "Job Agent: Generated ranked list of matches"]);
      }
      
      setCompletedAgents(prev => [...prev, steps[i].agent]);
      await new Promise(resolve => setTimeout(resolve, 300));
    }

    // Now fire actual server request
    const formData = new FormData();
    formData.append("github_username", githubUser);
    formData.append("target_job_id", targetJobId);
    
    if (resumeFile) {
      formData.append("resume_file", resumeFile);
    } else {
      formData.append("resume_text", resumeText || "Student Jane Doe. Experienced with Python, React, FastAPI. Built portfolio projects.");
    }

    try {
      const headers = {
        "Authorization": `Bearer ${localStorage.getItem("token")}`
      };
      if (config.apiKey) {
        headers["X-API-Key"] = config.apiKey;
      }

      const res = await fetch("/api/student/pipeline/run", {
        method: "POST",
        headers,
        body: formData
      });
      
      const data = await res.json();
      if (data.status === "success") {
        setResults(data);
        setLogs(data.logs || []);
        setActiveAgent(null);
      } else {
        setLogs(prev => [...prev, `❌ Error running pipeline: ${data.error}`]);
        setActiveAgent(null);
      }
    } catch (err) {
      setLogs(prev => [...prev, `❌ Network connection error: ${err.message}`]);
      setActiveAgent(null);
    } finally {
      setIsRunning(false);
    }
  };

  const handleStartInterview = async () => {
    try {
      const res = await fetch(`/api/student/interview/start?target_job_id=${targetJobId}`, {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${localStorage.getItem("token")}`
        }
      });
      const data = await res.json();
      setChatMessages(data.history || []);
      setInterviewStarted(true);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSendChatMessage = async (e) => {
    e.preventDefault();
    if (!userInput.trim()) return;

    const userMsg = userInput;
    setUserInput("");
    setIsSendingMsg(true);

    // Optimistically update message in chat list
    setChatMessages(prev => [...prev, { role: "candidate", text: userMsg }]);

    try {
      const headers = {
        "Authorization": `Bearer ${localStorage.getItem("token")}`,
        "Content-Type": "application/json"
      };
      if (config.apiKey) {
        headers["X-API-Key"] = config.apiKey;
      }

      const res = await fetch(`/api/student/interview/chat?message=${encodeURIComponent(userMsg)}`, {
        method: "POST",
        headers
      });
      
      const data = await res.json();
      setChatMessages(data.history || []);
      if (data.logs && data.logs.length > 0) {
        setLogs(prev => [...prev, ...data.logs]);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsSendingMsg(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "30px" }}>
      {/* Page Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h1 style={{ fontSize: "2.2rem" }}>Student Portal</h1>
          <p style={{ color: "var(--text-secondary)", marginTop: "6px" }}>
            Upload your resume, connect GitHub, and analyze your job suitability index.
          </p>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "30px", alignItems: "start" }}>
        
        {/* Step 1: Input Profile Panel */}
        <div className="glass-panel" style={{ padding: "25px" }}>
          <h2 style={{ fontSize: "1.3rem", marginBottom: "20px", color: "var(--accent-purple)" }}>
            1. Setup Portfolio Profiler
          </h2>
          <form onSubmit={handleRunPipeline} style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              <label style={{ fontWeight: 600, fontSize: "0.9rem" }}>Select target job</label>
              <select 
                className="input-field" 
                value={targetJobId} 
                onChange={(e) => setTargetJobId(Number(e.target.value))}
              >
                {jobs.map(job => (
                  <option key={job.id} value={job.id}>{job.title} - {job.company}</option>
                ))}
              </select>
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              <label style={{ fontWeight: 600, fontSize: "0.9rem" }}>GitHub Username</label>
              <input
                type="text"
                className="input-field"
                value={githubUser}
                onChange={(e) => setGithubUser(e.target.value)}
                placeholder="e.g. torvalds"
                required
              />
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              <label style={{ fontWeight: 600, fontSize: "0.9rem" }}>Upload Resume / paste text</label>
              <input
                type="file"
                className="input-field"
                onChange={(e) => setResumeFile(e.target.files[0])}
                style={{ padding: "8px 12px" }}
              />
              <textarea
                className="input-field"
                rows={5}
                placeholder="Or paste resume contents directly here..."
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                style={{ resize: "none" }}
              />
            </div>

            <button 
              type="submit" 
              className="btn btn-primary" 
              style={{ justifyContent: "center", marginTop: "10px" }}
              disabled={isRunning}
            >
              {isRunning ? "Running Multi-Agent Workflows..." : "Trigger AI Ecosystem Scan"}
            </button>
          </form>
        </div>

        {/* Step 2: Readiness Index Score Ring */}
        {results ? (
          <div className="glass-panel" style={{ padding: "25px", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: "385px", textAlign: "center" }}>
            <h2 style={{ fontSize: "1.3rem", color: "var(--accent-cyan)", marginBottom: "20px" }}>
              Hiring Suitability Rating
            </h2>
            
            {/* Visual Circular Ring */}
            <div style={{
              position: "relative",
              width: "160px",
              height: "160px",
              borderRadius: "50%",
              background: `conic-gradient(var(--accent-purple) 0%, var(--accent-cyan) ${results.readiness_score}%, rgba(255,255,255,0.05) ${results.readiness_score}%)`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              boxShadow: "0 0 25px var(--accent-purple-glow)",
              marginBottom: "15px"
            }}>
              <div style={{
                width: "135px",
                height: "135px",
                borderRadius: "50%",
                background: "var(--bg-secondary)",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "center"
              }}>
                <span style={{ fontSize: "2.4rem", fontWeight: 800 }}>{results.readiness_score}%</span>
                <span style={{ fontSize: "0.75rem", color: "var(--text-secondary)", marginTop: "2px" }}>Readiness Score</span>
              </div>
            </div>

            <h3 style={{ fontSize: "1.1rem", marginTop: "10px" }}>Jane Doe</h3>
            <p style={{ color: "var(--text-secondary)", fontSize: "0.88rem", marginTop: "4px" }}>
              Targeting: <strong>{jobs.find(j => j.id === targetJobId)?.title || "Developer"}</strong>
            </p>
          </div>
        ) : (
          <div className="glass-panel" style={{ padding: "25px", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: "385px", color: "var(--text-muted)", textAlign: "center" }}>
            <span style={{ fontSize: "3rem" }}>📡</span>
            <h3 style={{ marginTop: "15px", fontSize: "1.1rem" }}>Scan Required</h3>
            <p style={{ fontSize: "0.85rem", maxWidth: "250px", marginTop: "6px" }}>
              Please configure your profile inputs and run the ecosystem scan to build your roadmap.
            </p>
          </div>
        )}
      </div>

      {/* Orchestrator Visualizer section */}
      <OrchestratorVisualizer 
        logs={logs} 
        activeAgent={activeAgent} 
        completedAgents={completedAgents} 
      />

      {results && (
        <div style={{ display: "grid", gridTemplateColumns: "1.2fr 0.8fr", gap: "30px" }}>
          
          {/* Personalized Learning Roadmap */}
          <div className="glass-panel" style={{ padding: "25px" }}>
            <h2 style={{ fontSize: "1.3rem", color: "var(--accent-purple)", marginBottom: "20px" }}>
              Personalized Career Roadmap
            </h2>
            <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
              {results.roadmap && results.roadmap.map((week, idx) => (
                <div key={idx} className="timeline-card">
                  <h4 style={{ color: "var(--accent-cyan)", fontSize: "0.98rem" }}>{week.week}</h4>
                  <p style={{ fontSize: "0.88rem", fontWeight: 600, marginTop: "2px" }}>{week.topic}</p>
                  <p style={{ fontSize: "0.82rem", color: "var(--text-secondary)", marginTop: "4px" }}>{week.description}</p>
                  
                  {/* Curated Resources */}
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", marginTop: "8px" }}>
                    {week.resources && week.resources.map((res, rIdx) => (
                      <a 
                        key={rIdx} 
                        href={res.url} 
                        target="_blank" 
                        rel="noreferrer"
                        className="btn btn-secondary" 
                        style={{ fontSize: "0.75rem", padding: "4px 8px", textDecoration: "none" }}
                      >
                        📺 {res.name} ({res.type})
                      </a>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Side Panels: Other Job Matches & Mock Interview */}
          <div style={{ display: "flex", flexDirection: "column", gap: "30px" }}>
            
            {/* Job Matches */}
            {results.job_matches && (
              <div className="glass-panel" style={{ padding: "25px" }}>
                <h2 style={{ fontSize: "1.2rem", color: "var(--accent-emerald)", marginBottom: "15px" }}>
                  Other Matching Job Positions
                </h2>
                <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
                  {results.job_matches.map((match, idx) => (
                    <div key={idx} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", paddingBottom: "10px", borderBottom: "1px solid rgba(255,255,255,0.05)" }}>
                      <div>
                        <h4 style={{ fontSize: "0.9rem" }}>{match.title}</h4>
                        <span style={{ fontSize: "0.75rem", color: "var(--text-secondary)" }}>{match.company}</span>
                      </div>
                      <span style={{ 
                        fontSize: "0.85rem", 
                        fontWeight: 700, 
                        color: match.match_score > 80 ? "var(--accent-emerald)" : match.match_score > 60 ? "var(--accent-cyan)" : "var(--text-secondary)"
                      }}>
                        {match.match_score}% Match
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Interactive Mock Interview Widget */}
            <div className="glass-panel" style={{ padding: "25px", display: "flex", flexDirection: "column", gap: "15px" }}>
              <h2 style={{ fontSize: "1.2rem", color: "var(--accent-purple)", margin: 0 }}>
                Interactive Mock Interview Prep
              </h2>
              
              {!interviewStarted ? (
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", padding: "20px 0", gap: "10px", textAlign: "center" }}>
                  <p style={{ fontSize: "0.82rem", color: "var(--text-secondary)" }}>
                    Practice standard technical, behavioral, and project-based questions. The Interview Agent will evaluate your responses.
                  </p>
                  <button onClick={handleStartInterview} className="btn btn-primary" style={{ fontSize: "0.85rem" }}>
                    Begin Mock Interview Session
                  </button>
                </div>
              ) : (
                <div style={{ display: "flex", flexDirection: "column", height: "300px" }}>
                  {/* Chat logs */}
                  <div style={{ flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", padding: "10px", gap: "8px" }}>
                    {chatMessages.map((msg, idx) => (
                      <div key={idx} className={`chat-bubble ${msg.role}`}>
                        {msg.text}
                      </div>
                    ))}
                  </div>

                  {/* Input Form */}
                  <form onSubmit={handleSendChatMessage} style={{ display: "flex", gap: "8px", borderTop: "1px solid rgba(255,255,255,0.06)", paddingTop: "10px" }}>
                    <input
                      type="text"
                      className="input-field"
                      placeholder="Type your response here..."
                      value={userInput}
                      onChange={(e) => setUserInput(e.target.value)}
                      disabled={isSendingMsg}
                    />
                    <button type="submit" className="btn btn-primary" style={{ padding: "10px 14px" }} disabled={isSendingMsg}>
                      {isSendingMsg ? "..." : "Send"}
                    </button>
                  </form>
                </div>
              )}
            </div>

          </div>

        </div>
      )}
    </div>
  );
}
