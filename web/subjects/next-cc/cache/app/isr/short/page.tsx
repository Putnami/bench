import { cacheLife } from "next/cache";
import { Suspense } from "react";
import { fetchRows } from "../../../lib/content";
import { Counter } from "../../counter";
import { Rows } from "../../rows";

// A variant of /isr (web/SPEC.md, "Variants of a page"): the same component with a short-lived cache. With
// `expire` under 5 minutes Next.js leaves it out of the prerender: a dynamic hole inside <Suspense>, served
// from its cache and put into the page's shell on every request.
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

export default function IsrShortPage() {
  return (
    <Suspense fallback={null}>
      <IsrContent />
    </Suspense>
  );
}
