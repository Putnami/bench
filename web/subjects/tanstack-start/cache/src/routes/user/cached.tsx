import { createFileRoute } from "@tanstack/react-router";
import { Counter } from "../../components/counter";
import { Rows } from "../../components/rows";
import { getUserContent } from "../../lib/content.functions";

// Per-user page, the way the TanStack Start ISR guide shows a user-specific page: a private
// Cache-Control for the browser, no shared cache. TanStack Start has no server cache: the server
// renders the page for every request.
export const Route = createFileRoute("/user/cached")({
  loader: () => getUserContent(),
  headers: () => ({
    "Cache-Control": "private, max-age=60",
  }),
  component: UserCachedPage,
});

function UserCachedPage() {
  const { uid, items } = Route.useLoaderData();
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
