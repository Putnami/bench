import { cacheLife } from "next/cache";
import { Suspense } from "react";
import { fetchRows } from "../../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

// ISR on time: the content is cached and revalidated once 5 s have passed. With `expire` at 10 minutes
// the cache is not short-lived, so Next.js prerenders the whole page at build (`next build` lists /isr
// as static, revalidate 5s, expire 10m) and serves it from its cache, regenerated in the background
// once 5 s have passed. A short-lived cache, `expire` under 5 minutes, is left out of the prerender:
// a dynamic hole inside <Suspense>, put into the page's shell on every request.
async function IsrContent() {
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

export default function IsrPage() {
  return (
    <Suspense fallback={null}>
      <IsrContent />
    </Suspense>
  );
}
