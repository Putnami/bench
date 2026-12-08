import { cacheLife } from "next/cache";
import { fetchRows } from "../../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

// Static: the whole page is cached for good and prerendered at build.
export default async function StaticPage() {
  "use cache";
  cacheLife("max");
  const items = await fetchRows(1000);
  return (
    <>
      <h1>Static</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
