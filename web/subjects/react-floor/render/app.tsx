// The pages of the floor, with no server: server.tsx serves them on Bun, server.node.tsx on Node.js, and
// client.tsx hydrates them in the browser. They inline the page data as JSON, the minimum a hydrating
// framework sends, and the client reads it back instead of building it again.
import { type ReactNode, Suspense, use } from "react";

function Shell({ children, data }: { children: ReactNode; data?: unknown }) {
  return (
    <html lang="en">
      <head>
        <meta charSet="utf-8" />
        <title>SSR bench</title>
      </head>
      <body>
        <header style={{ display: "flex", gap: "1rem", padding: "0.5rem 1rem", borderBottom: "1px solid #ddd" }}>
          <strong>SSR bench</strong>
          <nav style={{ display: "flex", gap: "1rem" }}>
            <a href="/">Home</a>
            <a href="/table/100">Table</a>
            <a href="/nested/a/b/c">Nested</a>
          </nav>
        </header>
        <main style={{ padding: "1rem" }}>{children}</main>
        <footer style={{ padding: "1rem", color: "#666" }}>Rendered on the server</footer>
        {data === undefined ? null : (
          <script
            type="application/json"
            id="data"
            dangerouslySetInnerHTML={{ __html: JSON.stringify(data).replace(/</g, "\\u003c") }}
          />
        )}
      </body>
    </html>
  );
}

interface Row {
  id: number;
  name: string;
  price: string;
}

function Table({ rows, items }: { rows: number; items: Row[] }) {
  return (
    <>
      <h1>Table {rows}</h1>
      <table>
        <thead>
          <tr>
            <th>Id</th>
            <th>Name</th>
            <th>Price</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id}>
              <td>{item.id}</td>
              <td>{item.name}</td>
              <td>{item.price}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

function Level({ n, children }: { n: number; children: ReactNode }) {
  return (
    <section>
      <h2>Level {n}</h2>
      <nav>
        <a href={`#l${n}-1`}>Link 1</a> <a href={`#l${n}-2`}>Link 2</a> <a href={`#l${n}-3`}>Link 3</a>{" "}
        <a href={`#l${n}-4`}>Link 4</a> <a href={`#l${n}-5`}>Link 5</a>
      </nav>
      {children}
    </section>
  );
}

function Entries({ data }: { data: Promise<number[]> }) {
  const list = use(data);
  return (
    <ul>
      {list.map((i) => (
        <li key={i}>Entry {i}</li>
      ))}
    </ul>
  );
}

/** What a path answers: plain text, or a page to render with its status. */
export type Answer = { text: string } | { page: ReactNode; status: number };

const notFound = (): Answer => ({ page: <Shell><h1>Not found</h1></Shell>, status: 404 });

/** The page of a path. The client passes the data the server inlined; the server builds it. */
export function route(pathname: string, data?: { rows: number; items: Row[] }): Answer {
  if (pathname === "/health") return { text: "ok" };
  if (pathname === "/")
    return {
      page: (
        <Shell>
          <h1>Hello SSR</h1>
          <p>This page is rendered on the server for each request.</p>
        </Shell>
      ),
      status: 200,
    };
  const table = /^\/table\/(\d+)$/.exec(pathname);
  if (table) {
    const rows = Number(table[1]);
    if (rows < 1 || rows > 5000) return notFound();
    const items: Row[] = data?.items ?? [];
    if (!data) for (let i = 1; i <= rows; i++) items.push({ id: i, name: `Item ${i}`, price: (i * 1.5).toFixed(2) });
    return {
      page: (
        <Shell data={{ rows, items }}>
          <Table rows={rows} items={items} />
        </Shell>
      ),
      status: 200,
    };
  }
  if (pathname === "/nested/a/b/c")
    return {
      page: (
        <Shell>
          <Level n={1}>
            <Level n={2}>
              <Level n={3}>
                <h1>Nested</h1>
              </Level>
            </Level>
          </Level>
        </Shell>
      ),
      status: 200,
    };
  if (pathname === "/stream") {
    const data = new Promise<number[]>((resolve) =>
      setTimeout(() => resolve(Array.from({ length: 50 }, (_, i) => i + 1)), 20),
    );
    return {
      page: (
        <Shell>
          <h1>Stream</h1>
          <Suspense fallback={<p>Loading</p>}>
            <Entries data={data} />
          </Suspense>
        </Shell>
      ),
      status: 200,
    };
  }
  return notFound();
}
