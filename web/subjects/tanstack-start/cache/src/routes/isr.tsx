import { createFileRoute } from "@tanstack/react-router";
import { Counter } from "../components/counter";
import { Rows } from "../components/rows";
import { getIsrContent } from "../lib/content.functions";

// ISR on time, the way the TanStack Start ISR guide shows it: Cache-Control headers for a CDN, which
// keeps the page 5 s and then regenerates it. TanStack Start has no server cache: without a CDN, the
// server renders the page for every request.
export const Route = createFileRoute("/isr")({
  loader: () => getIsrContent(),
  headers: () => ({
    "Cache-Control": "public, max-age=5, s-maxage=5, stale-while-revalidate=86400",
  }),
  component: IsrPage,
});

function IsrPage() {
  const { generatedAt, items } = Route.useLoaderData();
  return (
    <>
      <h1>ISR</h1>
      <p>
        Generated at <span id="generated-at">{generatedAt}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}
