// The bench's data source: a 20 ms fetch, as a database or an upstream API would take,
// then rows built in memory. The content version lives on globalThis so the publish
// endpoint and the pages share it whatever chunk each was bundled in.
export interface Row {
  id: number;
  name: string;
  price: string;
}

const store = globalThis as unknown as { __benchVersion?: number; __benchFetches?: number };

export function contentVersion(): number {
  return store.__benchVersion ?? 1;
}

export function publish(): number {
  store.__benchVersion = contentVersion() + 1;
  return store.__benchVersion;
}

// The calls of fetchRows, counted on globalThis like the version. On SIGUSR2 the process prints
// `bench-fetches <calls>` on stdout: the harness reads it around a measured window, to count the
// answers that were not cache hits (web/SPEC.md, part B). The first call sets the handler, so a
// process that never fetched prints nothing, and the module has no side effect when it loads.
type Process = { on?: (signal: string, listener: () => void) => unknown; stdout?: { write(text: string): unknown } };

function countFetch(): void {
  if (store.__benchFetches === undefined) {
    const proc = (globalThis as unknown as { process?: Process }).process;
    if (proc?.on && proc.stdout) {
      const stdout = proc.stdout;
      proc.on('SIGUSR2', () => stdout.write(`bench-fetches ${store.__benchFetches ?? 0}\n`));
    }
  }
  store.__benchFetches = (store.__benchFetches ?? 0) + 1;
}

export async function fetchRows(count: number, prefix = 'Item'): Promise<Row[]> {
  countFetch();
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
