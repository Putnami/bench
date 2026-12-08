import { createFileRoute } from "@tanstack/react-router";
import { Counter } from "../components/counter";
import { Rows } from "../components/rows";
import { getTaggedContent } from "../lib/content.functions";

// ISR on demand, the way the TanStack Start ISR guide shows it: a CDN keeps the page (s-maxage) until
// POST /publish purges it through the CDN's API. TanStack Start has no server cache and no tags:
// without a CDN, the server renders the page for every request.
export const Route = createFileRoute("/tagged")({
  loader: () => getTaggedContent(),
  headers: () => ({
    "Cache-Control": "public, max-age=0, s-maxage=31536000",
  }),
  component: TaggedPage,
});

function TaggedPage() {
  const { version, items } = Route.useLoaderData();
  return (
    <>
      <h1>Tagged</h1>
      <p>
        Content version <span id="version">{version}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}
