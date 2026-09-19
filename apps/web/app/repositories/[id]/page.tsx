"use client";

import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function RepositoryPage({ params }: { params: { id: string } }) {
  const [tab, setTab] = useState<string>("Overview");
  const [files, setFiles] = useState<any[]>([]);
  const [arch, setArch] = useState<any>(null);
  const [deps, setDeps] = useState<any[]>([]);
  const [security, setSecurity] = useState<any>(null);

  useEffect(() => {
    fetch(`${API}/api/v1/repositories/${params.id}/files`)
      .then((r) => r.json())
      .then(setFiles)
      .catch(() => {});

    fetch(`${API}/api/v1/repositories/${params.id}/architecture`)
      .then((r) => r.json())
      .then(setArch)
      .catch(() => {});

    fetch(`${API}/api/v1/repositories/${params.id}/dependencies`)
      .then((r) => r.json())
      .then(setDeps)
      .catch(() => {});

    fetch(`${API}/api/v1/repositories/${params.id}/security`)
      .then((r) => r.json())
      .then(setSecurity)
      .catch(() => {});
  }, [params.id]);

  const tabs = ["Overview", "Architecture", "Code", "Dependencies", "Security", "Tests"];

  return (
    <div style={{ display: "grid", gap: 20 }}>
      <div>
        <div style={{ fontFamily: "monospace", fontSize: 12, color: "#555b64" }}>Repository</div>
        <h1 style={{ fontSize: 22, margin: "4px 0", fontFamily: "monospace" }}>{params.id.slice(0, 8)}…</h1>
      </div>

      <div style={{ display: "flex", gap: 8, borderBottom: "1px solid #23262c", paddingBottom: 8 }}>
        {tabs.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            style={{
              background: tab === t ? "#1c2128" : "transparent",
              color: tab === t ? "#e6e9ee" : "#9aa0aa",
              border: tab === t ? "1px solid #33383f" : "1px solid transparent",
              borderRadius: 6,
              padding: "6px 14px",
              fontSize: 13,
              cursor: "pointer",
            }}
          >
            {t}
          </button>
        ))}
      </div>

      <section style={{ border: "1px solid #23262c", borderRadius: 8, background: "#12151a", padding: 20 }}>
        {tab === "Overview" && (
          <div style={{ display: "grid", gap: 16 }}>
            <h3 style={{ fontSize: 14, margin: 0 }}>Repository Summary</h3>
            <p style={{ fontSize: 13, color: "#9aa0aa", margin: 0, lineHeight: 1.6 }}>
              {arch?.architecture_summary || "Analyzing repository architecture and frameworks..."}
            </p>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: 12, marginTop: 8 }}>
              <div style={{ background: "#161b22", padding: 12, borderRadius: 6, border: "1px solid #23262c" }}>
                <div style={{ fontSize: 11, color: "#9aa0aa" }}>FILES</div>
                <div style={{ fontSize: 18, fontWeight: 700 }}>{files.length}</div>
              </div>
              <div style={{ background: "#161b22", padding: 12, borderRadius: 6, border: "1px solid #23262c" }}>
                <div style={{ fontSize: 11, color: "#9aa0aa" }}>FRAMEWORKS</div>
                <div style={{ fontSize: 14, fontWeight: 600 }}>{arch?.frameworks?.join(", ") || "Standard Library"}</div>
              </div>
              <div style={{ background: "#161b22", padding: 12, borderRadius: 6, border: "1px solid #23262c" }}>
                <div style={{ fontSize: 11, color: "#9aa0aa" }}>TEST SUITES</div>
                <div style={{ fontSize: 18, fontWeight: 700 }}>{arch?.test_suites?.length || 0}</div>
              </div>
            </div>
          </div>
        )}

        {tab === "Architecture" && (
          <div style={{ display: "grid", gap: 12 }}>
            <h3 style={{ fontSize: 14, margin: 0 }}>Architecture Graph &amp; Boundaries</h3>
            <div style={{ fontSize: 12, color: "#9aa0aa" }}>
              Entrypoints: {arch?.entrypoints?.join(", ") || "None identified"}
            </div>
            <div style={{ border: "1px dashed #23262c", borderRadius: 6, padding: 24, textAlign: "center", background: "#0d0f12" }}>
              <div style={{ color: "#e8622c", fontSize: 13, fontWeight: 600, marginBottom: 8 }}>React Flow Visual Graph</div>
              <div style={{ fontSize: 12, color: "#9aa0aa" }}>
                Entities and dependency relationships loaded from Knowledge Graph engine.
              </div>
            </div>
          </div>
        )}

        {tab === "Code" && (
          <div style={{ display: "grid", gap: 8 }}>
            <h3 style={{ fontSize: 14, margin: 0 }}>Files ({files.length})</h3>
            <div style={{ maxHeight: 400, overflowY: "auto" }}>
              {files.map((f) => (
                <div key={f.path} style={{ fontFamily: "monospace", fontSize: 13, padding: "4px 0", borderBottom: "1px solid #1a1d22", display: "flex", justifyContent: "space-between" }}>
                  <span>{f.path}</span>
                  <span style={{ color: "#555b64" }}>{f.language}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {tab === "Dependencies" && (
          <div style={{ display: "grid", gap: 12 }}>
            <h3 style={{ fontSize: 14, margin: 0 }}>Manifest Dependencies</h3>
            {deps.length === 0 ? (
              <p style={{ fontSize: 13, color: "#555b64" }}>No external dependencies detected in manifests.</p>
            ) : (
              <table style={{ width: "100%", fontSize: 13, textAlign: "left", borderCollapse: "collapse" }}>
                <thead>
                  <tr style={{ color: "#9aa0aa", borderBottom: "1px solid #23262c" }}>
                    <th style={{ padding: 8 }}>Package</th>
                    <th style={{ padding: 8 }}>Version</th>
                    <th style={{ padding: 8 }}>Ecosystem</th>
                  </tr>
                </thead>
                <tbody>
                  {deps.map((d) => (
                    <tr key={d.name} style={{ borderBottom: "1px solid #1a1d22" }}>
                      <td style={{ padding: 8, fontFamily: "monospace" }}>{d.name}</td>
                      <td style={{ padding: 8, color: "#9aa0aa" }}>{d.version}</td>
                      <td style={{ padding: 8, color: "#555b64" }}>{d.ecosystem}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}

        {tab === "Security" && (
          <div style={{ display: "grid", gap: 12 }}>
            <h3 style={{ fontSize: 14, margin: 0 }}>Security &amp; Vulnerability Audit</h3>
            <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
              <span style={{ color: security?.passed ? "#3fb950" : "#f85149", fontWeight: 700, fontSize: 14 }}>
                {security?.passed ? "✓ Security Scan Passed" : "⚠ Findings Detected"}
              </span>
              <span style={{ fontSize: 12, color: "#9aa0aa" }}>
                ({security?.findings_count || 0} findings)
              </span>
            </div>
            {security?.findings?.map((f: any, idx: number) => (
              <div key={idx} style={{ background: "#161b22", padding: 10, borderRadius: 6, fontSize: 12, border: "1px solid #23262c" }}>
                <span style={{ color: f.severity === "HIGH" ? "#f85149" : "#d29922", fontWeight: 700 }}>[{f.severity}]</span> {f.rule} in <code>{f.file_path}:{f.line_number}</code>
              </div>
            ))}
          </div>
        )}

        {tab === "Tests" && (
          <div style={{ display: "grid", gap: 12 }}>
            <h3 style={{ fontSize: 14, margin: 0 }}>Automated Test Map</h3>
            <p style={{ fontSize: 13, color: "#9aa0aa", margin: 0 }}>
              Test framework: <strong>{arch?.test_framework || "pytest"}</strong>
            </p>
            {arch?.test_suites?.map((t: string) => (
              <div key={t} style={{ fontFamily: "monospace", fontSize: 13, padding: "4px 0", color: "#3fb950" }}>
                ● {t}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
