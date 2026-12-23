import { cacheLife } from "next/cache";
import { fetchRows } from "../../../lib/content";
import { Counter } from "../../counter";
import { Rows } from "../../rows";

// A variant of /isr (web/SPEC.md, "Variants of a page"): `'use cache'` on the page itself, not on a component
// inside <Suspense>, with the cache life of /isr.
export default async function IsrCachedPage() {
  "use cache";
  cacheLife({ stale: 60, revalidate: 5, expire: 600 });
  const generatedAt = Date.now();
  const items = await fetchRows(1000);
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
