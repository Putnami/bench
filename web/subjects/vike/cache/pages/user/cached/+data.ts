// https://vike.dev/data and https://vike.dev/headers. Vike has no server cache (https://vike.dev/nextjs#caching):
// the page renders on every request, as /user/live does.
import type { PageContextServer } from "vike/types";
import { fetchRows, uidFromCookie } from "../../../lib/content";

export type Data = Awaited<ReturnType<typeof data>>;

export async function data(pageContext: PageContextServer) {
  const uid = uidFromCookie(pageContext.headers?.cookie);
  return { uid, items: uid ? await fetchRows(100, `User ${uid} item`) : [] };
}
