import { unstable_cache } from "next/cache";
import { cookies } from "next/headers";
import { fetchRows, uidFromCookie } from "../../../lib/content";
import { Counter } from "../../counter";
import { Rows } from "../../rows";

// Per-user page: reading the cookie makes the page dynamic, so Next.js renders it for every
// request. What it can cache is the user's data, keyed by the user, for 60 s.
const userRows = unstable_cache(async (uid: string) => fetchRows(100, `User ${uid} item`), ["user-rows"], {
  revalidate: 60,
});

export default async function UserCachedPage() {
  const uid = uidFromCookie(`uid=${(await cookies()).get("uid")?.value ?? ""}`);
  const items = uid ? await userRows(uid) : [];
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
