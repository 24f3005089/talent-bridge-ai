import React, { useState } from "react";

export default function SettingsModal({ onClose, config, onUpdateConfig }) {
  const [apiKey, setApiKey] = useState(config.apiKey || "");
  const [demoMode, setDemoMode] = useState(config.demoMode);

  const handleSave = () => {
    onUpdateConfig({ apiKey, demoMode });
    onClose();
  };

  return (
    <div style={{
      position: "fixed",
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      backgroundColor: "rgba(0, 0, 0, 0.75)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      zIndex: 1000,
      backdropFilter: "blur(4px)"
    }}>
      <div className="glass-panel" style={{
        width: "90%",
        maxWidth: "500px",
        padding: "30px",
        display: "flex",
        flexDirection: "column",
        gap: "20px",
        position: "relative"
      }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h2 className="gradient-text" style={{ fontSize: "1.5rem" }}>System Configurations</h2>
          <button 
            onClick={onClose} 
            className="btn btn-secondary" 
            style={{ padding: "4px 10px", borderRadius: "50%", minWidth: "30px", height: "30px" }}
          >
            ✕
          </button>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
          <label style={{ fontWeight: 600, fontSize: "0.95rem" }}>Execution Mode</label>
          <div style={{ display: "flex", gap: "10px" }}>
            <button
              onClick={() => setDemoMode(true)}
              className={`btn ${demoMode ? "btn-primary" : "btn-secondary"}`}
              style={{ flex: 1, justifyContent: "center" }}
            >
              Demo / Simulation Mode
            </button>
            <button
              onClick={() => setDemoMode(false)}
              className={`btn ${!demoMode ? "btn-primary" : "btn-secondary"}`}
              style={{ flex: 1, justifyContent: "center" }}
            >
              Live API Mode
            </button>
          </div>
          <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)", marginTop: "4px" }}>
            {demoMode 
              ? "✔ Using high-fidelity local models. Runs instantly and completely free without requiring credentials."
              : "⚠ Connects directly to Google's Gemini models using HTTP. Requires a valid API Key."}
          </span>
        </div>

        {!demoMode && (
          <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
            <label style={{ fontWeight: 600, fontSize: "0.95rem" }}>Gemini API Key</label>
            <input
              type="password"
              placeholder="AIzaSy..."
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              className="input-field"
            />
            <span style={{ fontSize: "0.78rem", color: "var(--accent-rose)" }}>
              🔑 Keys are stored only in your local browser state and are transmitted securely to the server per request.
            </span>
          </div>
        )}

        <div style={{ display: "flex", justifyContent: "flex-end", gap: "10px", marginTop: "10px" }}>
          <button onClick={onClose} className="btn btn-secondary">Cancel</button>
          <button onClick={handleSave} className="btn btn-primary">Save Changes</button>
        </div>
      </div>
    </div>
  );
}
