import type { NextPage } from "next";
import type { AppProps } from "next/app";
import Head from "next/head";
import type { ReactElement, ReactNode } from "react";

// The per-page layout pattern of the Next.js docs (pages/building-your-application/routing/pages-and-layouts).
export type NextPageWithLayout<P = object> = NextPage<P> & {
  getLayout?: (page: ReactElement) => ReactNode;
};

type AppPropsWithLayout = AppProps & { Component: NextPageWithLayout };

export default function App({ Component, pageProps }: AppPropsWithLayout) {
  const getLayout = Component.getLayout ?? ((page) => page);
  return (
    <>
      <Head>
        <title>SSR bench</title>
      </Head>
      <header style={{ display: "flex", gap: "1rem", padding: "0.5rem 1rem", borderBottom: "1px solid #ddd" }}>
        <strong>SSR bench</strong>
        <nav style={{ display: "flex", gap: "1rem" }}>
          <a href="/">Home</a>
          <a href="/table/100">Table</a>
          <a href="/nested/a/b/c">Nested</a>
        </nav>
      </header>
      <main style={{ padding: "1rem" }}>{getLayout(<Component {...pageProps} />)}</main>
      <footer style={{ padding: "1rem", color: "#666" }}>Rendered on the server</footer>
    </>
  );
}
