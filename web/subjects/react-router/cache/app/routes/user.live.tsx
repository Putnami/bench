import { fetchRows, uidFromCookie } from "../lib/content";
import { UserPage } from "../user-page";

import type { Route } from "./+types/user.live";

// The same page with no cache header: the reference the cached page is measured against.
export async function loader({ request }: Route.LoaderArgs) {
  const uid = uidFromCookie(request.headers.get("Cookie"));
  return { uid, items: uid ? await fetchRows(100, `User ${uid} item`) : [] };
}

export default function UserLive({ loaderData }: Route.ComponentProps) {
  return <UserPage uid={loaderData.uid} items={loaderData.items} />;
}
