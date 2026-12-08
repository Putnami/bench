// The pages of the floor of part B and their cache, with no server: server.tsx serves them on Bun,
// server.node.tsx on Node.js. The cache is written by hand, in memory, in the same process: what a page
// cache costs before any framework.
// - Static pages ("/", "/static") render once at start-up, before the server listens.
// - "/isr" serves its last render; a request after 5 s also starts one render in the background
//   (stale-while-revalidate), and the next requests get the new render once it is done.
// - "/tagged" is cached under the tag "content"; POST /publish drops the tag's pages, and the next
//   request renders again.
// - "/user/cached" is cached per user (the uid cookie, "guest" without one) for 60 s.
// - "/user/live" renders every request.
// The counter is a React island: a page that has one loads counter.js, which hydrates the counter alone.
// The document pages ("/", the 404 page) load no script.
import { readFileSync } from "node:fs";
import type { ReactNode } from "react";
import { contentVersion, fetchRows, publish, type Row, uidFromCookie } from "./content";
import { CounterButton } from "./counter";

function Shell({ children, island }: { children: ReactNode; island: boolean }) {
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
            <a href="/static">Static</a>
            <a href="/user/cached">User</a>
          </nav>
        </header>
        <main style={{ padding: "1rem" }}>{children}</main>
        <footer style={{ padding: "1rem", color: "#666" }}>Rendered on the server</footer>
        {island ? <script type="module" src="/counter.js" /> : null}
      </body>
    </html>
  );
}

function Counter() {
  return (
    <span data-island="counter">
      <CounterButton />
    </span>
  );
}

function Rows({ rows }: { rows: Row[] }) {
  return (
    <table>
      <thead>
        <tr>
          <th>Id</th>
          <th>Name</th>
          <th>Price</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id}>
            <td>{row.id}</td>
            <td>{row.name}</td>
            <td>{row.price}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** What a request answers. */
export interface Answer {
  status: number;
  type: string;
  body: string;
}

/** The pages and their cache on a renderer, which renders a document to its whole HTML. Returns the handler. */
export async function createApp(renderDocument: (node: ReactNode) => Promise<string>) {
  const render = (node: ReactNode, island = true) => renderDocument(<Shell island={island}>{node}</Shell>);
  const counterJs = readFileSync(new URL("./counter.js", import.meta.url), "utf8");

  const home = () => render(
    <>
      <h1>Hello cache</h1>
      <p>The pages of the cache bench.</p>
    </>,
    false,
  );

  async function staticPage() {
    const rows = await fetchRows(1000);
    return render(
      <>
        <h1>Static</h1>
        <Counter />
        <Rows rows={rows} />
      </>,
    );
  }

  async function isrPage() {
    const rows = await fetchRows(1000);
    return render(
      <>
        <h1>ISR</h1>
        <p>
          Generated at <span id="generated-at">{Date.now()}</span>
        </p>
        <Counter />
        <Rows rows={rows} />
      </>,
    );
  }

  async function taggedPage() {
    const version = contentVersion();
    const rows = await fetchRows(1000);
    return render(
      <>
        <h1>Tagged</h1>
        <p>
          Content version <span id="version">{version}</span>
        </p>
        <Counter />
        <Rows rows={rows} />
      </>,
    );
  }

  async function userPage(uid: string | undefined) {
    const rows = uid ? await fetchRows(100, `User ${uid} item`) : [];
    return render(
      <>
        <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
        <Counter />
        {uid ? <Rows rows={rows} /> : null}
      </>,
    );
  }

  const html = (body: string, status = 200): Answer => ({ status, type: "text/html; charset=utf-8", body });

  // The cache: one entry per key, with the time it was rendered and its tags.
  interface Entry {
    html: string;
    at: number;
    tags: string[];
  }
  const cache = new Map<string, Entry>();
  const pending = new Map<string, { promise: Promise<Entry>; tags: string[] }>();
  let epoch = 0; // counts revalidations: a render that started before one is answered, not stored

  function fill(key: string, make: () => Promise<string>, tags: string[] = []): Promise<Entry> {
    const running = pending.get(key);
    if (running) return running.promise;
    const started = epoch;
    const promise = make().then((body) => {
      const entry = { html: body, at: Date.now(), tags };
      if (started === epoch || tags.length === 0) cache.set(key, entry);
      if (pending.get(key)?.promise === promise) pending.delete(key);
      return entry;
    });
    pending.set(key, { promise, tags });
    return promise;
  }

  // cached: a hit within ttl answers at once; a miss renders (one render per key at a time).
  async function cached(key: string, ttlMs: number, make: () => Promise<string>, tags: string[] = []) {
    const entry = cache.get(key);
    if (entry && Date.now() - entry.at < ttlMs) return entry.html;
    return (await fill(key, make, tags)).html;
  }

  // stale: answers the last render; after ttl, also starts a new render in the background.
  async function stale(key: string, ttlMs: number, make: () => Promise<string>) {
    const entry = cache.get(key);
    if (!entry) return (await fill(key, make)).html;
    if (Date.now() - entry.at >= ttlMs) void fill(key, make);
    return entry.html;
  }

  function revalidateTag(tag: string) {
    epoch++;
    for (const [key, entry] of cache) if (entry.tags.includes(tag)) cache.delete(key);
    for (const [key, run] of pending) if (run.tags.includes(tag)) pending.delete(key);
  }


  const pages = { home: await home(), static: await staticPage() };
  await fill("/isr", isrPage);
  const notFound = await render(<h1>Not found</h1>, false);

  return async function handle(method: string, pathname: string, cookie: string | null | undefined): Promise<Answer> {
    if (pathname === "/health") return { status: 200, type: "text/plain", body: "ok" };
    if (pathname === "/counter.js") return { status: 200, type: "text/javascript", body: counterJs };
    if (pathname === "/publish" && method === "POST") {
      const version = publish();
      revalidateTag("content");
      return { status: 200, type: "application/json", body: JSON.stringify({ version }) };
    }
    if (method !== "GET" && method !== "HEAD") return { status: 405, type: "text/plain", body: "Method Not Allowed" };
    switch (pathname) {
      case "/":
        return html(pages.home);
      case "/static":
        return html(pages.static);
      case "/isr":
        return html(await stale("/isr", 5_000, isrPage));
      case "/tagged":
        return html(await cached("/tagged", Number.POSITIVE_INFINITY, taggedPage, ["content"]));
      case "/user/cached": {
        const uid = uidFromCookie(cookie);
        return html(await cached(`/user/cached:${uid ?? "guest"}`, 60_000, () => userPage(uid)));
      }
      case "/user/live":
        return html(await userPage(uidFromCookie(cookie)));
    }
    return html(notFound, 404);
  };
}
