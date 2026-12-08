import { unstable_cache } from "next/cache";
import { contentVersion, fetchRows } from "../../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

// ISR on demand: the page is prerendered and its data tagged `content`; POST /publish
// revalidates the tag, which also expires the cached page.
export const dynamic = "force-static";

const loadContent = unstable_cache(
  async () => ({ version: contentVersion(), items: await fetchRows(1000) }),
  ["tagged-content"],
  { tags: ["content"] },
);

export default async function TaggedPage() {
  const { version, items } = await loadContent();
  return (
    <>
      <h1>Tagged</h1>
      <p>
        Content version <span id="version">{version}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}
