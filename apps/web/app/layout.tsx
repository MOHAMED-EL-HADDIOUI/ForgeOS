import type { Metadata } from "next";

export const metadata: Metadata = { title: "ForgeOS", description: "Verified engineering runs" };

const shell: React.CSSProperties = {
  background: "#0d0f12",
  color: "#e6e9ee",
  minHeight: "100vh",
  fontFamily: "Inter, system-ui, sans-serif",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={shell}>
        <header style={{ borderBottom: "1px solid #23262c", padding: "12px 24px", display: "flex", gap: 16 }}>
          <strong style={{ letterSpacing: 1 }}>FORGE<span style={{ color: "#e8622c" }}>OS</span></strong>
          <nav style={{ display: "flex", gap: 16, fontSize: 13 }}>
            <a href="/" style={{ color: "#9aa0aa" }}>Dashboard</a>
            <a href="/repositories" style={{ color: "#9aa0aa" }}>Repositories</a>
            <a href="/evaluations" style={{ color: "#555b64" }}>Evaluations (P2)</a>
          </nav>
        </header>
        <main style={{ padding: 24, maxWidth: 1200, margin: "0 auto" }}>{children}</main>
      </body>
    </html>
  );
}
