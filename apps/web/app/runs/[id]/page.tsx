"use client";

import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type Ev = { event: string; data: string };

/** Run page: streams GET /runs/{id}/events (SSE) and renders plan → activity → verification. */
export default function RunPage({ params }: { params: { id: string } }) {
  const [events, setEvents] = useState<Ev[]>([]);
  const [run, setRun] = useState<{ status: string; plan?: { goal?: string } } | null>(null);

  useEffect(() => {
    fetch(`${API}/api/v1/runs/${params.id}`).then((r) => r.json()).then(setRun).catch(() => {});
    const src = new EventSource(`${API}/api/v1/runs/${params.id}/events`);
    src.onmessage = (m) => setEvents((e) => [...e, { event: "message", data: m.data }]);
    src.addEventListener("agent_step", (m) => setEvents((e) => [...e, { event: "agent_step", data: (m as MessageEvent).data }]));
    src.addEventListener("tool_call", (m) => setEvents((e) => [...e, { event: "tool_call", data: (m as MessageEvent).data }]));
    return () => src.close();
  }, [params.id]);

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <h1 style={{ fontSize: 20, margin: 0 }}>Run <span style={{ fontFamily: "monospace" }}>{params.id.slice(0, 8)}…</span></h1>
      <div style={{ fontFamily: "monospace", fontSize: 13 }}>status: {run?.status ?? "loading…"}</div>
      {run?.plan && <p style={{ fontSize: 14 }}>{(run.plan as { goal?: string }).goal}</p>}
      <section style={{ border: "1px solid #23262c", borderRadius: 8, background: "#12151a", padding: 16 }}>
        <h3 style={{ fontSize: 12, textTransform: "uppercase", letterSpacing: 1, color: "#9aa0aa" }}>Agent activity (live)</h3>
        {events.length === 0 && <p style={{ color: "#555b64", fontSize: 13 }}>Waiting for events…</p>}
        {events.map((e, i) => (
          <div key={i} style={{ fontFamily: "monospace", fontSize: 12, padding: "2px 0" }}>
            <span style={{ color: "#e8622c" }}>{e.event}</span> {e.data}
          </div>
        ))}
      </section>
    </div>
  );
}
