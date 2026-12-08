import type { AppProps } from "next/app";
import Head from "next/head";

export default function App({ Component, pageProps }: AppProps) {
  return (
    <>
      <Head>
        <title>SSR bench</title>
      </Head>
      <header style={{ display: "flex", gap: "1rem", padding: "0.5rem 1rem", borderBottom: "1px solid #ddd" }}>
        <strong>SSR bench</strong>
        <nav style={{ display: "flex", gap: "1rem" }}>
          <a href="/">Home</a>
          <a href="/static">Static</a>
          <a href="/user/cached">User</a>
        </nav>
      </header>
      <main style={{ padding: "1rem" }}>
        <Component {...pageProps} />
      </main>
      <footer style={{ padding: "1rem", color: "#666" }}>Rendered on the server</footer>
    </>
  );
}
