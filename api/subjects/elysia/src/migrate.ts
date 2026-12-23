import type { SQL } from "bun";

/** Ordered list of schema migrations. Append only; never edit an applied entry. */
export const migrations: ReadonlyArray<{ version: number; name: string; sql: string }> = [
  {
    version: 1,
    name: "create_tasks",
    sql: `
			CREATE TABLE tasks (
				id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
				title text NOT NULL CHECK (char_length(title) BETWEEN 1 AND 200),
				done boolean NOT NULL DEFAULT false,
				created_at timestamptz NOT NULL DEFAULT now()
			);
			CREATE INDEX tasks_created_at_idx ON tasks (created_at DESC, id DESC);
		`,
  },
];

// Arbitrary constant that serializes concurrent migration runs across instances.
const LOCK_KEY = 727_001;

/** Applies every pending migration in one transaction. Returns the versions it applied. */
export async function migrate(sql: SQL): Promise<number[]> {
  return sql.begin(async (tx) => {
    await tx`SELECT pg_advisory_xact_lock(${LOCK_KEY})`;
    await tx`
			CREATE TABLE IF NOT EXISTS schema_migrations (
				version integer PRIMARY KEY,
				name text NOT NULL,
				applied_at timestamptz NOT NULL DEFAULT now()
			)
		`;
    const rows: { version: number }[] = await tx`SELECT version FROM schema_migrations`;
    const done = new Set(rows.map((r) => r.version));
    const applied: number[] = [];
    for (const m of migrations) {
      if (done.has(m.version)) continue;
      await tx.unsafe(m.sql);
      await tx`INSERT INTO schema_migrations (version, name) VALUES (${m.version}, ${m.name})`;
      applied.push(m.version);
    }
    return applied;
  });
}
