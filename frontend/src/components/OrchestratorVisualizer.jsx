import React, { useEffect, useRef } from "react";

export default function OrchestratorVisualizer({ logs, activeAgent, completedAgents }) {
  const logEndRef = useRef(null);

  // Auto-scroll logs
  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs]);

  const agentsList = [
    { id: "resume", name: "Resume Agent", description: "OCR & Skill Parser" },
    { id: "github", name: "GitHub Agent", description: "Repo Analyzer" },
    { id: "skill_gap", name: "Skill Gap Agent", description: "Competency Matcher" },
    { id: "learning", name: "Learning Agent", description: "Curator & Mentor" },
    { id: "job", name: "Job Agent", description: "Semantic Overlapper" }
  ];

  const getStatusClass = (agentId) => {
    if (activeAgent === agentId) return "active";
    if (completedAgents.includes(agentId)) return "completed";
    return "";
  };

  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: "20px", marginTop: "15px" }}>
      {/* Node Graph Panel */}
      <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "25px", minHeight: "350px", justifyContent: "center", position: "relative", overflow: "hidden" }}>
        <h3 style={{ fontSize: "1.1rem", borderBottom: "1px solid rgba(255,255,255,0.06)", paddingBottom: "10px", color: "var(--accent-cyan)" }}>
          ADK Orchestrator Graph
        </h3>
        
        {/* Dynamic Nodes Layout */}
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "center", gap: "20px 40px", padding: "10px", position: "relative", zIndex: 2 }}>
          {agentsList.map((agent, index) => (
            <React.Fragment key={agent.id}>
              {/* Node Card */}
              <div 
                className={`agent-node ${getStatusClass(agent.id)}`}
                style={{
                  display: "flex",
                  flexDirection: "column",
                  padding: "12px 18px",
                  borderRadius: "12px",
                  width: "140px",
                  cursor: "default"
                }}
              >
                <div style={{ fontSize: "0.88rem", fontWeight: 700 }}>{agent.name}</div>
                <div style={{ fontSize: "0.7rem", color: "var(--text-secondary)", marginTop: "4px" }}>{agent.description}</div>
                
                {/* Visual indicator of active state */}
                {activeAgent === agent.id && (
                  <div style={{ 
                    position: "absolute", 
                    top: "-5px", 
                    right: "-5px", 
                    width: "10px", 
                    height: "10px", 
                    borderRadius: "50%", 
                    backgroundColor: "var(--accent-cyan)", 
                    boxShadow: "0 0 10px var(--accent-cyan)" 
                  }}/>
                )}
                {completedAgents.includes(agent.id) && (
                  <div style={{ 
                    position: "absolute", 
                    top: "-5px", 
                    right: "-5px", 
                    width: "10px", 
                    height: "10px", 
                    borderRadius: "50%", 
                    backgroundColor: "var(--accent-emerald)", 
                    boxShadow: "0 0 10px var(--accent-emerald-glow)" 
                  }}/>
                )}
              </div>
              
              {/* Arrow Connector between nodes (except last) */}
              {index < agentsList.length - 1 && (
                <div style={{ 
                  display: "flex", 
                  alignItems: "center", 
                  color: activeAgent === agentsList[index+1].id ? "var(--accent-purple)" : completedAgents.includes(agent.id) ? "var(--accent-emerald)" : "var(--text-muted)",
                  fontWeight: 800,
                  fontSize: "1.2rem",
                  transition: "all 0.3s ease"
                }}>
                  ➔
                </div>
              )}
            </React.Fragment>
          ))}
        </div>

        {/* Ambient Backlight Glowing Effects */}
        <div style={{
          position: "absolute",
          top: "40%",
          left: "50%",
          transform: "translate(-50%, -50%)",
          width: "250px",
          height: "150px",
          background: "radial-gradient(ellipse, rgba(168, 85, 247, 0.08) 0%, transparent 70%)",
          pointerEvents: "none",
          zIndex: 1
        }}/>
      </div>

      {/* Real-time Thought Console Panel */}
      <div className="glass-panel" style={{ padding: "20px", display: "flex", flexDirection: "column", background: "rgba(7, 5, 15, 0.8)", height: "350px", boxSizing: "border-box" }}>
        <h3 style={{ fontSize: "1rem", borderBottom: "1px solid rgba(255,255,255,0.06)", paddingBottom: "10px", color: "var(--accent-purple)", display: "flex", justifyContent: "space-between" }}>
          <span>Agent Live Console</span>
          <span style={{ fontSize: "0.75rem", padding: "2px 6px", borderRadius: "4px", background: "rgba(168,85,247,0.15)" }}>
            {activeAgent ? "Orchestrating..." : "Idle"}
          </span>
        </h3>
        
        {/* Logs Listing */}
        <div style={{ flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: "8px", padding: "10px 0", fontSize: "0.82rem", fontFamily: "monospace" }}>
          {logs.length === 0 ? (
            <div style={{ color: "var(--text-muted)", fontStyle: "italic", textAlign: "center", marginTop: "80px" }}>
              Console ready. Start a pipeline to view log outputs...
            </div>
          ) : (
            logs.map((log, i) => {
              let color = "var(--text-secondary)";
              if (log.includes("Orchestrator")) color = "var(--accent-purple)";
              else if (log.includes("Resume Agent")) color = "var(--accent-cyan)";
              else if (log.includes("GitHub Agent")) color = "#facc15";
              else if (log.includes("Skill Gap")) color = "#fb923c";
              else if (log.includes("Learning")) color = "#a855f7";
              else if (log.includes("Job Agent")) color = "#10b981";
              
              return (
                <div key={i} style={{ color, lineBreak: "anywhere" }}>
                  {log}
                </div>
              );
            })
          )}
          <div ref={logEndRef} />
        </div>
      </div>
    </div>
  );
}
