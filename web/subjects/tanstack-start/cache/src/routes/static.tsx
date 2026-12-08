import { createFileRoute } from "@tanstack/react-router";
import { Counter } from "../components/counter";
import { Rows } from "../components/rows";
import { getRows } from "../lib/content.functions";

// Static: prerendered at build (vite.config.ts).
export const Route = createFileRoute("/static")({
  loader: () => getRows(),
  component: StaticPage,
});

function StaticPage() {
  const { items } = Route.useLoaderData();
  return (
    <>
      <h1>Static</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
