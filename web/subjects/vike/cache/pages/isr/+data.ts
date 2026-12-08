// https://vike.dev/data. Vike has no ISR outside Vercel (https://vike.dev/vercel#isr): the page renders on every request.
import { fetchRows } from "../../lib/content";

export type Data = Awaited<ReturnType<typeof data>>;

export async function data() {
  const generatedAt = Date.now();
  return { generatedAt, items: await fetchRows(1000) };
}
