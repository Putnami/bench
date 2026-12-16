import { Column, DateIso, Key, Repository, sqlSourceInline, Table, Uuid } from '@putnami/database';

export const TasksTable = Table('tasks', {
  id: Key(Uuid),
  title: Column(String),
  done: Column(Boolean),
  createdAt: Column(DateIso),
});

export interface Task {
  id: string;
  title: string;
  done: boolean;
  createdAt: string;
}

// Each column has its camelCase name (`created_at AS "createdAt"`), so a query returns the driver's rows
// with no copy (advanced-queries.md), and toTask maps each row once, as the other subjects do.
interface TaskRow {
  id: string;
  title: string;
  done: boolean;
  createdAt: Date;
}

function toTask(row: TaskRow): Task {
  return {
    id: row.id,
    title: row.title,
    done: row.done,
    createdAt: row.createdAt.toISOString(),
  };
}

export class TaskRepository extends Repository<typeof TasksTable> {
  constructor() {
    super(TasksTable);
  }

  async create(title: string, done: boolean): Promise<Task> {
    const sql = await this.conn();
    const [row] = await sql<TaskRow[]>`
      INSERT INTO tasks (title, done) VALUES (${title}, ${done})
      RETURNING id, title, done, created_at AS "createdAt"`;
    return toTask(row as TaskRow);
  }

  async byId(id: string): Promise<Task | undefined> {
    const sql = await this.conn('read');
    const [row] = await sql<TaskRow[]>`
      SELECT id, title, done, created_at AS "createdAt" FROM tasks WHERE id = ${id}`;
    return row ? toTask(row) : undefined;
  }

  async list(limit: number): Promise<Task[]> {
    const sql = await this.conn('read');
    const rows = await sql<TaskRow[]>`
      SELECT id, title, done, created_at AS "createdAt" FROM tasks
      ORDER BY created_at DESC, id DESC
      LIMIT ${limit}`;
    return rows.map(toTask);
  }

  async patch(id: string, changes: { title?: string; done?: boolean }): Promise<Task | undefined> {
    const sql = await this.conn();
    const [row] = await sql<TaskRow[]>`
      UPDATE tasks SET
        title = COALESCE(${changes.title ?? null}::text, title),
        done = COALESCE(${changes.done ?? null}::boolean, done)
      WHERE id = ${id}
      RETURNING id, title, done, created_at AS "createdAt"`;
    return row ? toTask(row) : undefined;
  }

  async remove(id: string): Promise<boolean> {
    const sql = await this.conn();
    const rows = await sql`DELETE FROM tasks WHERE id = ${id} RETURNING id`;
    return rows.length > 0;
  }
}

export const tasksMigrations = {
  name: 'tasks-migrations',
  migrationSources: () => [
    sqlSourceInline({
      namespace: 'tasks',
      datasource: { name: 'default', schema: 'public' },
      definitions: [
        {
          name: '20261201000000-create-tasks',
          sql: `
            CREATE TABLE tasks (
              id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
              title TEXT NOT NULL CHECK (char_length(title) BETWEEN 1 AND 200),
              done BOOLEAN NOT NULL DEFAULT false,
              created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            );
            CREATE INDEX tasks_created_at_idx ON tasks (created_at DESC, id DESC);
          `,
          down: 'DROP TABLE tasks;',
        },
      ],
    }),
  ],
};
