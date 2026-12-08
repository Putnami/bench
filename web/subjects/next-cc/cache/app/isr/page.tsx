import { cacheLife } from "next/cache";
import { Suspense } from "react";
import { fetchRows } from "../../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

// ISR on time: the content is cached and revalidated once 5 s have passed. A cache that short is
// not prerendered: Next.js asks for it inside <Suspense>, served from its cache at request time.
// `expire` stays under 5 minutes, the documented form of a short-lived cache: with `expire` at a year,
// the content rendered at build was served for good and never revalidated.
async function IsrContent() {
  "use cache";
  cacheLife({ stale: 5, revalidate: 5, expire: 60 });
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

export default function IsrPage() {
  return (
    <Suspense fallback={null}>
      <IsrContent />
    </Suspense>
  );
}
