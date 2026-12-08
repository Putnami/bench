import { fetchRows } from "../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

import type { Route } from "./+types/isr";

// React Router keeps no page or data cache on the server: this loader runs and the page renders for
// every request. Its documented way to cache a page is HTTP, with the `headers` export: s-maxage=5
// lets a shared cache (a CDN) keep the page for 5 s. The bench runs no CDN, so the header is only recorded.
export async function loader() {
  return { generatedAt: Date.now(), items: await fetchRows(1000) };
}

export function headers() {
  return { "Cache-Control": "s-maxage=5" };
}

export default function Isr({ loaderData }: Route.ComponentProps) {
  return (
    <>
      <h1>ISR</h1>
      <p>
        Generated at <span id="generated-at">{loaderData.generatedAt}</span>
      </p>
      <Counter />
      <Rows items={loaderData.items} />
    </>
  );
}
