import type { Provider } from '@nestjs/common';
import pg from 'pg';

/** The injection token of the PostgreSQL pool. */
export const PG_POOL = Symbol('PG_POOL');

/** The schema migrations, in order. Append only; never edit an applied one. */
const migrations: ReadonlyArray<{ version: number; name: string; sql: string }> = [
  {
    version: 1,
    name: 'create_tasks',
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

// The key of the advisory lock that serializes the migrations of concurrent processes.
const LOCK_KEY = 727_003;

/** Applies every pending migration in one transaction. */
async function migrate(pool: pg.Pool): Promise<void> {
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    await client.query('SELECT pg_advisory_xact_lock($1)', [LOCK_KEY]);
    await client.query(`CREATE TABLE IF NOT EXISTS schema_migrations (
      version integer PRIMARY KEY, name text NOT NULL, applied_at timestamptz NOT NULL DEFAULT now())`);
    const { rows } = await client.query<{ version: number }>('SELECT version FROM schema_migrations');
    const applied = new Set(rows.map((r) => r.version));
    for (const m of migrations) {
      if (applied.has(m.version)) continue;
      await client.query(m.sql);
      await client.query('INSERT INTO schema_migrations (version, name) VALUES ($1, $2)', [m.version, m.name]);
    }
    await client.query('COMMIT');
  } catch (err) {
    await client.query('ROLLBACK');
    throw err;
  } finally {
    client.release();
  }
}

/** The pool of at most 10 connections (api/SPEC.md), migrated before the application starts. */
export const poolProvider: Provider = {
  provide: PG_POOL,
  useFactory: async () => {
    const connectionString = process.env.DATABASE_URL;
    if (!connectionString) throw new Error('DATABASE_URL is required');
    const pool = new pg.Pool({ connectionString, max: 10 });
    await migrate(pool);
    return pool;
  },
};
