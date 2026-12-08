import { cacheLife } from "next/cache";
import { cookies } from "next/headers";
import { Suspense } from "react";
import { fetchRows, uidFromCookie } from "../../../lib/content";
import { Counter } from "../../counter";
import { Rows } from "../../rows";

// Per-user page: the shell is prerendered, the cookie is read at request time, and the user's
// part of the page is a cached component keyed by its argument, the user, for 60 s.
async function UserContent({ uid }: { uid: string | undefined }) {
  "use cache";
  cacheLife({ stale: 60, revalidate: 60, expire: 60 });
  const items = uid ? await fetchRows(100, `User ${uid} item`) : [];
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}

async function User() {
  const uid = uidFromCookie(`uid=${(await cookies()).get("uid")?.value ?? ""}`);
  return <UserContent uid={uid} />;
}

export default function UserCachedPage() {
  return (
    <Suspense fallback={null}>
      <User />
    </Suspense>
  );
}
