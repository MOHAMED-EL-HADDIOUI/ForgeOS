const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function getJSON(path: string) {
  const res = await fetch(`${API}${path}`, { cache: "no-store" });
  if (!res.ok) return null;
  return res.json();
}

function Card({ title, mono, children }: { title: string; mono?: string; children: React.ReactNode }) {
  return (
    <section style={{ border: "1px solid #23262c", borderRadius: 8, padding: 16, background: "#12151a" }}>
      <h3 style={{ margin: "0 0 4px", fontSize: 13, color: "#9aa0aa", textTransform: "uppercase", letterSpacing: 1 }}>{title}</h3>
      {mono && <div style={{ fontFamily: "monospace", fontSize: 12, color: "#555b64", marginBottom: 8 }}>{mono}</div>}
      {children}
    </section>
  );
}

export default async function Dashboard() {
  const health = await getJSON("/health");
  const repos = (await getJSON("/api/v1/repositories")) ?? [];
  return (
    <div style={{ display: "grid", gap: 16 }}>
      <h1 style={{ fontSize: 22, margin: 0 }}>Dashboard</h1>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(240px,1fr))", gap: 16 }}>
        <Card title="API" mono={API}>
          <span style={{ fontFamily: "monospace", fontSize: 13 }}>{health ? `● ${health.status} (${health.env})` : "○ unreachable"}</span>
        </Card>
        <Card title="Repositories" mono={`${repos.length} connected`}>
          {repos.length === 0 ? <p style={{ color: "#555b64", fontSize: 13 }}>No repositories yet. Add one to start a run.</p> :
            repos.map((r: { id: string; name: string; index_status: string }) => (
              <div key={r.id} style={{ fontSize: 13 }}><a href={`/repositories/${r.id}`}>{r.name}</a> <span style={{ color: "#555b64" }}>{r.index_status}</span></div>
            ))}
        </Card>
        <Card title="Verification" mono="M1 pipeline">
          <p style={{ fontSize: 13, color: "#9aa0aa" }}>format → lint → unit → typecheck → regression. Status <em>verified</em> only on real green gates.</p>
        </Card>
      </div>
      <Card title="Flagship demo" mono="Issue #142 · forgeos-demo-target">
        <p style={{ fontSize: 14 }}>Orders fail when discount is exactly 100% — <a href="/demo">open the demo run →</a></p>
      </Card>
    </div>
  );
}
