// https://vike.dev/data. Vike has no server cache and no tags (https://vike.dev/nextjs#caching): the page renders
// on every request, so it shows the current version.
import { contentVersion, fetchRows } from "../../lib/content";

export type Data = Awaited<ReturnType<typeof data>>;

export async function data() {
  return { version: contentVersion(), items: await fetchRows(1000) };
}
