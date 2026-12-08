import { fetchRows } from "../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

import type { Route } from "./+types/static";

// React Router keeps no page or data cache on the server: this loader runs and the page renders for
// every request. It is not pre-rendered (react-router.config.ts says why). The `headers` export sends
// the Cache-Control of the React Router docs' example, for a shared cache (a CDN). The bench runs no
// CDN, so the header is only recorded.
export async function loader() {
  return { items: await fetchRows(1000) };
}

export function headers() {
  return { "Cache-Control": "max-age=3600, s-maxage=86400" };
}

export default function Static({ loaderData }: Route.ComponentProps) {
  return (
    <>
      <h1>Static</h1>
      <Counter />
      <Rows items={loaderData.items} />
    </>
  );
}
