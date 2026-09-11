const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function getJSON(path: string) {
  const res = await fetch(`${API}${path}`, { cache: "no-store" });
  if (!res.ok) return null;
  return res.json();
}

export default async function RepositoryPage({ params }: { params: { id: string } }) {
  const files = (await getJSON(`/api/v1/repositories/${params.id}/files`)) ?? [];
  const byLang: Record<string, number> = {};
  for (const f of files as { language: string }[]) byLang[f.language] = (byLang[f.language] ?? 0) + 1;
  return (
    <div style={{ display: "grid", gap: 16 }}>
      <h1 style={{ fontSize: 20, margin: 0, fontFamily: "monospace" }}>{params.id.slice(0, 8)}…</h1>
      <div style={{ display: "flex", gap: 16, fontSize: 13, color: "#9aa0aa" }}>
        {["Overview", "Code", "Issues", "Agent Runs"].map((t, i) => (
          <span key={t} style={{ fontWeight: i === 1 ? 700 : 400, color: i === 1 ? "#e6e9ee" : undefined }}>{t}</span>
        ))}
        <span style={{ color: "#555b64" }}>PRs · Commits · Deps · Security · Tests (P2)</span>
      </div>
      <section style={{ border: "1px solid #23262c", borderRadius: 8, background: "#12151a", padding: 16 }}>
        <div style={{ fontFamily: "monospace", fontSize: 12, color: "#555b64", marginBottom: 8 }}>
          {files.length} files · {Object.entries(byLang).map(([k, v]) => `${k}:${v}`).join("  ")}
        </div>
        {(files as { path: string; language: string }[]).slice(0, 100).map((f) => (
          <div key={f.path} style={{ fontFamily: "monospace", fontSize: 13, padding: "2px 0" }}>
            {f.path} <span style={{ color: "#555b64" }}>{f.language}</span>
          </div>
        ))}
      </section>
    </div>
  );
}
