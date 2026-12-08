// https://vike.dev/data and https://vike.dev/headers: the user is the `uid` cookie, read on every request.
import type { PageContextServer } from "vike/types";
import { fetchRows, uidFromCookie } from "../../../lib/content";

export type Data = Awaited<ReturnType<typeof data>>;

export async function data(pageContext: PageContextServer) {
  const uid = uidFromCookie(pageContext.headers?.cookie);
  return { uid, items: uid ? await fetchRows(100, `User ${uid} item`) : [] };
}
