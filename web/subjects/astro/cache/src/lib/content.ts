// The bench's data source: a 20 ms fetch, as a database or an upstream API would take,
// then rows built in memory. The content version lives on globalThis so the publish
// endpoint and the pages share it whatever chunk each was bundled in.
export interface Row {
  id: number;
  name: string;
  price: string;
}

const store = globalThis as unknown as { __benchVersion?: number };

export function contentVersion(): number {
  return store.__benchVersion ?? 1;
}

export function publish(): number {
  store.__benchVersion = contentVersion() + 1;
  return store.__benchVersion;
}

export async function fetchRows(count: number, prefix = 'Item'): Promise<Row[]> {
  await new Promise((resolve) => setTimeout(resolve, 20));
  const rows: Row[] = [];
  for (let i = 1; i <= count; i++) rows.push({ id: i, name: `${prefix} ${i}`, price: (i * 1.5).toFixed(2) });
  return rows;
}

/** The user a request carries: the `uid` cookie, a positive integer, else none. */
export function uidFromCookie(cookie: string | null | undefined): string | undefined {
  const match = /(?:^|;\s*)uid=(\d{1,9})(?:;|$)/.exec(cookie ?? '');
  return match?.[1];
}
