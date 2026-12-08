// https://vike.dev/data: with pre-rendering, the data hook runs once, at build.
import { fetchRows } from "../../lib/content";

export type Data = Awaited<ReturnType<typeof data>>;

export async function data() {
  return { items: await fetchRows(1000) };
}
