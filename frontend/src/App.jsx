import React, { useState, useEffect } from "react";
import StudentDashboard from "./components/StudentDashboard";
import RecruiterDashboard from "./components/RecruiterDashboard";
import SettingsModal from "./components/SettingsModal";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token") || "");
  const [role, setRole] = useState(localStorage.getItem("role") || "");
  const [name, setName] = useState(localStorage.getItem("name") || "");
  
  // Auth Form State
  const [isLogin, setIsLogin] = useState(true);
  const [authName, setAuthName] = useState("");
  const [authEmail, setAuthEmail] = useState("");
  const [authPassword, setAuthPassword] = useState("");
  const [authRole, setAuthRole] = useState("student");
  const [authError, setAuthError] = useState("");
  
  // Configuration State (Gemini API and Mode)
  const [config, setConfig] = useState({
    apiKey: localStorage.getItem("gemini_api_key") || "",
    demoMode: localStorage.getItem("demo_mode") !== "false" // Default to Demo/Simulation mode
  });
  
  const [showSettings, setShowSettings] = useState(false);

  const handleUpdateConfig = (newConfig) => {
    setConfig(newConfig);
    if (newConfig.apiKey) {
      localStorage.setItem("gemini_api_key", newConfig.apiKey);
    } else {
      localStorage.removeItem("gemini_api_key");
    }
    localStorage.setItem("demo_mode", String(newConfig.demoMode));
  };

  const handleAuthSubmit = async (e) => {
    e.preventDefault();
    setAuthError("");
    const endpoint = isLogin ? "/api/auth/login" : "/api/auth/register";
    
    const formData = new FormData();
    formData.append("email", authEmail);
    formData.append("password", authPassword);
    formData.append("role", authRole);
    if (!isLogin) {
      formData.append("name", authName);
    }

    try {
      const res = await fetch(endpoint, {
        method: "POST",
        body: formData
      });
      const data = await res.json();
      
      if (res.ok && data.status === "success") {
        if (isLogin) {
          localStorage.setItem("token", data.token);
          localStorage.setItem("role", data.role);
          localStorage.setItem("name", data.name);
          setToken(data.token);
          setRole(data.role);
          setName(data.name);
        } else {
          alert("Account created successfully! Please log in.");
          setIsLogin(true);
        }
      } else {
        setAuthError(data.detail || "Authentication failed. Check your inputs.");
      }
    } catch (err) {
      setAuthError("Could not connect to FastAPI server. Ensure it is running.");
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("role");
    localStorage.removeItem("name");
    setToken("");
    setRole("");
    setName("");
  };

  if (!token) {
    return (
      <div style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        minHeight: "100vh",
        padding: "20px",
        boxSizing: "border-box"
      }}>
        <div className="glass-panel" style={{
          width: "100%",
          maxWidth: "420px",
          padding: "35px",
          display: "flex",
          flexDirection: "column",
          gap: "20px"
        }}>
          <div style={{ textAlign: "center" }}>
            <h1 className="gradient-text" style={{ fontSize: "2.2rem", fontWeight: 800 }}>TalentBridge AI</h1>
            <p style={{ color: "var(--text-secondary)", marginTop: "8px", fontSize: "0.95rem" }}>
              AI-Powered Hiring Ecosystem
            </p>
          </div>

          <form onSubmit={handleAuthSubmit} style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
            {!isLogin && (
              <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
                <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>Name / Company Name</label>
                <input
                  type="text"
                  className="input-field"
                  value={authName}
                  onChange={(e) => setAuthName(e.target.value)}
                  placeholder="e.g. Jane Doe or Google"
                  required
                />
              </div>
            )}

            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>Email Address</label>
              <input
                type="email"
                className="input-field"
                value={authEmail}
                onChange={(e) => setAuthEmail(e.target.value)}
                placeholder="jane.doe@vibeuniversity.edu"
                required
              />
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>Password</label>
              <input
                type="password"
                className="input-field"
                value={authPassword}
                onChange={(e) => setAuthPassword(e.target.value)}
                placeholder="••••••••"
                required
              />
            </div>

            <div style={{ display: "flex", flexDirection: "column", gap: "6px" }}>
              <label style={{ fontSize: "0.85rem", fontWeight: 600 }}>Choose your role</label>
              <div style={{ display: "flex", gap: "10px" }}>
                <button
                  type="button"
                  onClick={() => setAuthRole("student")}
                  className={`btn ${authRole === "student" ? "btn-primary" : "btn-secondary"}`}
                  style={{ flex: 1, justifyContent: "center" }}
                >
                  Student
                </button>
                <button
                  type="button"
                  onClick={() => setAuthRole("recruiter")}
                  className={`btn ${authRole === "recruiter" ? "btn-primary" : "btn-secondary"}`}
                  style={{ flex: 1, justifyContent: "center" }}
                >
                  Recruiter
                </button>
              </div>
            </div>

            {authError && (
              <span style={{ fontSize: "0.82rem", color: "var(--accent-rose)", textAlign: "center" }}>
                ⚠️ {authError}
              </span>
            )}

            <button type="submit" className="btn btn-primary" style={{ justifyContent: "center", marginTop: "10px" }}>
              {isLogin ? "Sign In" : "Create Account"}
            </button>
          </form>

          <div style={{ textAlign: "center", fontSize: "0.85rem" }}>
            <span style={{ color: "var(--text-secondary)" }}>
              {isLogin ? "New to TalentBridge? " : "Already have an account? "}
            </span>
            <button
              onClick={() => {
                setIsLogin(!isLogin);
                setAuthError("");
              }}
              style={{
                background: "none",
                border: "none",
                color: "var(--accent-cyan)",
                cursor: "pointer",
                fontWeight: 600,
                padding: 0
              }}
            >
              {isLogin ? "Register here" : "Sign in here"}
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard-grid">
      {/* Side Navigation panel */}
      <div className="sidebar">
        <div style={{ display: "flex", gap: "8px", flexDirection: "column" }}>
          <h2 className="gradient-text" style={{ fontSize: "1.4rem", fontWeight: 800 }}>TalentBridge AI</h2>
          <span style={{ fontSize: "0.72rem", padding: "3px 8px", background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.06)", borderRadius: "10px", width: "fit-content", textTransform: "uppercase" }}>
            {role} mode
          </span>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: "10px", flex: 1, marginTop: "20px" }}>
          <button className="btn btn-secondary" style={{ width: "100%", justifyContent: "flex-start", background: "rgba(255,255,255,0.04)" }}>
            ⚡ Main Dashboard
          </button>
          <button onClick={() => setShowSettings(true)} className="btn btn-secondary" style={{ width: "100%", justifyContent: "flex-start" }}>
            ⚙ Configurations
          </button>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
          <div style={{ display: "flex", flexDirection: "column", gap: "2px" }}>
            <span style={{ fontSize: "0.82rem", color: "var(--text-secondary)" }}>Welcome back,</span>
            <span style={{ fontSize: "0.95rem", fontWeight: 700 }}>{name}</span>
          </div>
          <button onClick={handleLogout} className="btn btn-secondary" style={{ border: "1px solid rgba(244,63,94,0.3)", color: "var(--accent-rose)", width: "100%", justifyContent: "center" }}>
            Sign Out
          </button>
        </div>
      </div>

      {/* Main Panel Content Area */}
      <div className="main-content">
        {role === "student" ? (
          <StudentDashboard config={config} />
        ) : (
          <RecruiterDashboard config={config} />
        )}
      </div>

      {/* Global Config Modal */}
      {showSettings && (
        <SettingsModal
          config={config}
          onUpdateConfig={handleUpdateConfig}
          onClose={() => setShowSettings(false)}
        />
      )}
    </div>
  );
}
