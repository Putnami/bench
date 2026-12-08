import { Suspense } from "react";
import { Await } from "react-router";

import type { Route } from "./+types/stream";

export function loader() {
  // Not awaited: the promise streams to the page, which renders its fallback until it resolves.
  const entries = new Promise<number[]>((resolve) =>
    setTimeout(() => resolve(Array.from({ length: 50 }, (_, i) => i + 1)), 20),
  );
  return { entries };
}

export default function Stream({ loaderData }: Route.ComponentProps) {
  return (
    <>
      <h1>Stream</h1>
      <Suspense fallback={<p>Loading</p>}>
        <Await resolve={loaderData.entries}>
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
