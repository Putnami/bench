import { cookies } from "next/headers";
import { fetchRows, uidFromCookie } from "../../../lib/content";
import { Counter } from "../../counter";
import { Rows } from "../../rows";

// The same page with no cache: the reference the cache is measured against.
export default async function UserLivePage() {
  const uid = uidFromCookie(`uid=${(await cookies()).get("uid")?.value ?? ""}`);
  const items = uid ? await fetchRows(100, `User ${uid} item`) : [];
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
