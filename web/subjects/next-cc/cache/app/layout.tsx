import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = { title: "SSR bench" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header style={{ display: "flex", gap: "1rem", padding: "0.5rem 1rem", borderBottom: "1px solid #ddd" }}>
          <strong>SSR bench</strong>
          <nav style={{ display: "flex", gap: "1rem" }}>
            <a href="/">Home</a>
            <a href="/static">Static</a>
            <a href="/user/cached">User</a>
          </nav>
        </header>
        <main style={{ padding: "1rem" }}>{children}</main>
        <footer style={{ padding: "1rem", color: "#666" }}>Rendered on the server</footer>
      </body>
    </html>
  );
}
