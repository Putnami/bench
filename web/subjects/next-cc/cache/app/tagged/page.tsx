import { cacheLife, cacheTag } from "next/cache";
import { contentVersion, fetchRows } from "../../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

// ISR on demand: the page is cached under the `content` tag until POST /publish revalidates it.
export default async function TaggedPage() {
  "use cache";
  cacheLife("max");
  cacheTag("content");
  const version = contentVersion();
  const items = await fetchRows(1000);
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
