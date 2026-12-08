import { fetchRows } from "../../lib/content";
import { Counter } from "../counter";
import { Rows } from "../rows";

// ISR on time: served from the full route cache, regenerated once 5 s have passed.
export const revalidate = 5;

export default async function IsrPage() {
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
