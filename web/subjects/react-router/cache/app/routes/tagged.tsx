import { contentVersion, fetchRows } from "../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

import type { Route } from "./+types/tagged";

// React Router has no cache tags and no on-demand revalidation: this loader runs and the page renders
// for every request, so it shows a new content version at the next request after POST /publish.
export async function loader() {
  return { version: contentVersion(), items: await fetchRows(1000) };
}

export default function Tagged({ loaderData }: Route.ComponentProps) {
  return (
    <>
      <h1>Tagged</h1>
      <p>
        Content version <span id="version">{loaderData.version}</span>
      </p>
      <Counter />
      <Rows items={loaderData.items} />
    </>
  );
}
