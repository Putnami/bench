import { fetchRows, uidFromCookie } from "../lib/content";
import { UserPage } from "../user-page";

import type { Route } from "./+types/user.cached";

// React Router keeps no page or data cache on the server: this loader runs and the page renders for
// every request. Its documented way to cache a page is HTTP, with the `headers` export: the page
// belongs to one user, so only that user's browser may keep it (private), for 60 s.
export async function loader({ request }: Route.LoaderArgs) {
  const uid = uidFromCookie(request.headers.get("Cookie"));
  return { uid, items: uid ? await fetchRows(100, `User ${uid} item`) : [] };
}

export function headers() {
  return { "Cache-Control": "private, max-age=60" };
}

export default function UserCached({ loaderData }: Route.ComponentProps) {
  return <UserPage uid={loaderData.uid} items={loaderData.items} />;
}
