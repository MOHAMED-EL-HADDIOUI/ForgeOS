import type { Metadata } from "next";

export const metadata: Metadata = { title: "ForgeOS — AI Software Engineering Platform", description: "Verified engineering runs" };

const shell: React.CSSProperties = {
  background: "#0d0f12",
  color: "#e6e9ee",
  minHeight: "100vh",
  fontFamily: "Inter, system-ui, -apple-system, sans-serif",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={shell}>
        <header style={{ borderBottom: "1px solid #23262c", padding: "12px 24px", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
            <a href="/" style={{ textDecoration: "none", color: "#e6e9ee", letterSpacing: 1, fontWeight: 700 }}>
              FORGE<span style={{ color: "#e8622c" }}>OS</span>
            </a>
            <nav style={{ display: "flex", gap: 18, fontSize: 13 }}>
              <a href="/" style={{ color: "#9aa0aa", textDecoration: "none" }}>Dashboard</a>
              <a href="/repositories" style={{ color: "#9aa0aa", textDecoration: "none" }}>Repositories</a>
              <a href="/evaluations" style={{ color: "#9aa0aa", textDecoration: "none" }}>Evaluations</a>
              <a href="/settings" style={{ color: "#9aa0aa", textDecoration: "none" }}>Settings</a>
            </nav>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span style={{ fontSize: 12, color: "#3fb950", background: "#161b22", padding: "3px 8px", borderRadius: 12, border: "1px solid #23262c" }}>
              ● Verified Engine Online
            </span>
          </div>
        </header>
        <main style={{ padding: 24, maxWidth: 1280, margin: "0 auto" }}>{children}</main>
      </body>
    </html>
  );
}
