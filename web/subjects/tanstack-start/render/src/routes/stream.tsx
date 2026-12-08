import { Suspense } from "react";
import { Await, createFileRoute } from "@tanstack/react-router";

function entries(): Promise<number[]> {
  return new Promise((resolve) => setTimeout(() => resolve(Array.from({ length: 50 }, (_, i) => i + 1)), 20));
}

// The loader returns the promise unawaited: the page streams at once, the list when it resolves.
export const Route = createFileRoute("/stream")({
  loader: () => ({ entries: entries() }),
  component: StreamPage,
});

function StreamPage() {
  const { entries } = Route.useLoaderData();
  return (
    <>
      <h1>Stream</h1>
      <Suspense fallback={<p>Loading</p>}>
        <Await promise={entries}>
          {(list) => (
            <ul>
              {list.map((i) => (
                <li key={i}>Entry {i}</li>
              ))}
            </ul>
          )}
        </Await>
      </Suspense>
    </>
  );
}
