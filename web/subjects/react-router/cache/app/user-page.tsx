import type { Row } from "./lib/content";
import { Counter } from "./counter";
import { Rows } from "./rows";

// The page of /user/cached and /user/live: the same markup, so the two differ only by their cache.
export function UserPage({ uid, items }: { uid: string | undefined; items: Row[] }) {
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
