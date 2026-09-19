export default function SettingsPage() {
  return (
    <div style={{ display: "grid", gap: 24, maxWidth: 840 }}>
      <div>
        <h1 style={{ fontSize: 22, margin: "0 0 6px" }}>Platform Settings</h1>
        <p style={{ fontSize: 14, color: "#9aa0aa", margin: 0 }}>
          Manage LLM providers, sandbox isolation policies, and GitHub integration.
        </p>
      </div>

      <section style={{ border: "1px solid #23262c", borderRadius: 8, background: "#12151a", padding: 20, display: "grid", gap: 16 }}>
        <h3 style={{ fontSize: 13, textTransform: "uppercase", letterSpacing: 1, color: "#9aa0aa", margin: 0 }}>
          Model Provider Routing
        </h3>
        <div style={{ display: "grid", gap: 12 }}>
          <div>
            <label style={{ display: "block", fontSize: 12, color: "#9aa0aa", marginBottom: 6 }}>Active Provider</label>
            <select style={{ width: "100%", background: "#0d0f12", border: "1px solid #23262c", color: "#e6e9ee", padding: "8px 12px", borderRadius: 6, fontSize: 13 }}>
              <option>Ollama (Local / Offline) — http://localhost:11434/v1</option>
              <option>OpenAI Compatible Gateway</option>
              <option>Anthropic (Claude 3.5 Sonnet)</option>
              <option>Google Gemini (Gemini 1.5 Pro)</option>
            </select>
          </div>
          <div>
            <label style={{ display: "block", fontSize: 12, color: "#9aa0aa", marginBottom: 6 }}>Model Name</label>
            <input
              type="text"
              defaultValue="ornith:latest"
              style={{ width: "100%", background: "#0d0f12", border: "1px solid #23262c", color: "#e6e9ee", padding: "8px 12px", borderRadius: 6, fontSize: 13, fontFamily: "monospace" }}
            />
          </div>
        </div>
      </section>

      <section style={{ border: "1px solid #23262c", borderRadius: 8, background: "#12151a", padding: 20, display: "grid", gap: 16 }}>
        <h3 style={{ fontSize: 13, textTransform: "uppercase", letterSpacing: 1, color: "#9aa0aa", margin: 0 }}>
          Sandbox Execution Policies
        </h3>
        <div style={{ display: "grid", gap: 10, fontSize: 13 }}>
          <label style={{ display: "flex", alignItems: "center", gap: 8, cursor: "pointer" }}>
            <input type="radio" name="policy" defaultChecked />
            <span><strong>SAFE_EXECUTION</strong> (Default: Ephemeral container / sandboxed subprocess, network disabled)</span>
          </label>
          <label style={{ display: "flex", alignItems: "center", gap: 8, cursor: "pointer", color: "#9aa0aa" }}>
            <input type="radio" name="policy" />
            <span><strong>READ_ONLY</strong> (Only analysis, symbol extraction, and linting allowed)</span>
          </label>
          <label style={{ display: "flex", alignItems: "center", gap: 8, cursor: "pointer", color: "#9aa0aa" }}>
            <input type="radio" name="policy" />
            <span><strong>PRIVILEGED</strong> (Requires explicit admin approval before execution)</span>
          </label>
        </div>
      </section>

      <section style={{ border: "1px solid #23262c", borderRadius: 8, background: "#12151a", padding: 20, display: "grid", gap: 16 }}>
        <h3 style={{ fontSize: 13, textTransform: "uppercase", letterSpacing: 1, color: "#9aa0aa", margin: 0 }}>
          GitHub Integration
        </h3>
        <div>
          <label style={{ display: "block", fontSize: 12, color: "#9aa0aa", marginBottom: 6 }}>Personal Access Token / GitHub App</label>
          <input
            type="password"
            defaultValue="ghp_************************************"
            style={{ width: "100%", background: "#0d0f12", border: "1px solid #23262c", color: "#e6e9ee", padding: "8px 12px", borderRadius: 6, fontSize: 13, fontFamily: "monospace" }}
          />
          <span style={{ fontSize: 12, color: "#555b64", display: "block", marginTop: 4 }}>
            Stored securely server-side; never exposed to agent models.
          </span>
        </div>
      </section>
    </div>
  );
}
