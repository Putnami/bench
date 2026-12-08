import { fetchRows } from "../../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

// Static: no dynamic API, so Next.js prerenders the page at build.
export const dynamic = "force-static";

export default async function StaticPage() {
  const items = await fetchRows(1000);
  return (
    <>
      <h1>Static</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
