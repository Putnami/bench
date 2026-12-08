// https://vike.dev/data
import { render } from "vike/abort";
import type { PageContextServer } from "vike/types";

export interface Row {
  id: number;
  name: string;
  price: string;
}

export type Data = Awaited<ReturnType<typeof data>>;

export async function data(pageContext: PageContextServer) {
  const raw = pageContext.routeParams.rows;
  const rows = /^\d+$/.test(raw) ? Number(raw) : Number.NaN;
  if (!Number.isInteger(rows) || rows < 1 || rows > 5000) throw render(404, "rows out of range");
  const items: Row[] = [];
  for (let i = 1; i <= rows; i++) items.push({ id: i, name: `Item ${i}`, price: (i * 1.5).toFixed(2) });
  return { rows, items };
}
