import { FLAGSHIP_DEMO_ISSUE, flagshipChecks } from "../../demo";

export default function DemoPage() {
  const checks = flagshipChecks();
  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div>
        <div style={{ fontFamily: "monospace", fontSize: 12, color: "#555b64" }}>Issue #{FLAGSHIP_DEMO_ISSUE.id} · {FLAGSHIP_DEMO_ISSUE.repo} · {FLAGSHIP_DEMO_ISSUE.endpoint}</div>
        <h1 style={{ fontSize: 22, margin: "4px 0" }}>{FLAGSHIP_DEMO_ISSUE.title}</h1>
      </div>
      <section style={{ border: "1px solid #23262c", borderRadius: 8, background: "#12151a", padding: 16 }}>
        {checks.map((c) => (
          <div key={c.label} style={{ display: "flex", gap: 8, padding: "6px 0", borderBottom: "1px solid #1a1d22", fontSize: 14 }}>
            <span style={{ color: "#3fb950" }}>✓</span>
            <span>{c.label}</span>
            {c.detail && <span style={{ marginLeft: "auto", fontFamily: "monospace", fontSize: 12, color: "#9aa0aa" }}>{c.detail}</span>}
          </div>
        ))}
        <div style={{ display: "flex", gap: 12, marginTop: 16 }}>
          <button style={{ background: "#1c2128", color: "#e6e9ee", border: "1px solid #33383f", borderRadius: 6, padding: "8px 16px" }}>View Diff</button>
          <button style={{ background: "#e8622c", color: "#fff", border: 0, borderRadius: 6, padding: "8px 16px" }}>Approve &amp; Create PR</button>
        </div>
      </section>
    </div>
  );
}
