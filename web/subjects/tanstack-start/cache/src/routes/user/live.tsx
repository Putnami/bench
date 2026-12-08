import { createFileRoute } from "@tanstack/react-router";
import { Counter } from "../../components/counter";
import { Rows } from "../../components/rows";
import { getUserContent } from "../../lib/content.functions";

// The same page with no cache: the reference the cache is measured against.
export const Route = createFileRoute("/user/live")({
  loader: () => getUserContent(),
  component: UserLivePage,
});

function UserLivePage() {
  const { uid, items } = Route.useLoaderData();
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
