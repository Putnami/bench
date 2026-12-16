import { zValidator } from "@hono/zod-validator";
import type { SQL } from "bun";
import { type Context, Hono } from "hono";
import { HTTPException } from "hono/http-exception";
import { z } from "zod";

type Row = { id: string; title: string; done: boolean; created_at: Date };

export interface Task {
  id: string;
  title: string;
  done: boolean;
  createdAt: string;
}

const toTask = (row: Row): Task => ({
  id: row.id,
  title: row.title,
  done: row.done,
  createdAt: row.created_at.toISOString(),
});

const title = z.string().min(1).max(200);
const taskInput = z.object({ title, done: z.boolean().optional() });
const taskPatch = z.strictObject({ title: title.optional(), done: z.boolean().optional() });
const idParam = z.object({ id: z.uuid() });
const listQuery = z.object({ limit: z.coerce.number().int().min(1).max(100).default(20) });
const checkBody = z.object({ items: z.array(z.unknown()) });
const columns = "id, title, done, created_at";

// zValidator answers 400 with the issues as JSON; this hook keeps that status with a short body.
const invalid = (target: string) => (result: { success: boolean }, c: Context) => {
  if (!result.success) return c.json({ error: `invalid ${target}` }, 400);
};

/** The field POST /tasks/check reports for an item, or undefined when the item is valid. */
function invalidField(item: unknown): "title" | "done" | undefined {
  const result = taskInput.safeParse(item);
  if (result.success) return undefined;
  return result.error.issues[0]?.path[0] === "done" ? "done" : "title";
}

/** The app as Hono documents it, no middleware added (README, "Profiles"). */
export function createApp(sql: SQL) {
  const app = new Hono();

  app.notFound((c) => c.json({ error: "route not found" }, 404));
  app.onError((err, c) => {
    if (err instanceof HTTPException) {
      return err.res ?? c.json({ error: err.message }, err.status);
    }
    console.error(err);
    return c.json({ error: "internal error" }, 500);
  });

  app.get("/health", (c) => c.json({ status: "ok" }));

  app.post("/tasks", zValidator("json", taskInput, invalid("body")), async (c) => {
    const body = c.req.valid("json");
    const [row]: Row[] = await sql`
      INSERT INTO tasks (title, done) VALUES (${body.title}, ${body.done ?? false})
      RETURNING ${sql.unsafe(columns)}`;
    return c.json(toTask(row as Row), 201);
  });

  app.post("/tasks/check", zValidator("json", checkBody, invalid("body")), (c) => {
    const { items } = c.req.valid("json");
    const rejected: { index: number; field: "title" | "done" }[] = [];
    items.forEach((item, index) => {
      const field = invalidField(item);
      if (field) rejected.push({ index, field });
    });
    return c.json({ accepted: items.length - rejected.length, rejected });
  });

  app.get("/tasks", zValidator("query", listQuery, invalid("query")), async (c) => {
    const { limit } = c.req.valid("query");
    const rows: Row[] = await sql`
      SELECT ${sql.unsafe(columns)} FROM tasks ORDER BY created_at DESC, id DESC LIMIT ${limit}`;
    return c.json({ items: rows.map(toTask) });
  });

  app.get("/tasks/:id", zValidator("param", idParam, invalid("id")), async (c) => {
    const { id } = c.req.valid("param");
    const [row]: Row[] = await sql`SELECT ${sql.unsafe(columns)} FROM tasks WHERE id = ${id}`;
    return row ? c.json(toTask(row)) : c.json({ error: "task not found" }, 404);
  });

  app.patch(
    "/tasks/:id",
    zValidator("param", idParam, invalid("id")),
    zValidator("json", taskPatch, invalid("body")),
    async (c) => {
      const { id } = c.req.valid("param");
      const body = c.req.valid("json");
      const [row]: Row[] = await sql`
        UPDATE tasks SET
          title = COALESCE(${body.title ?? null}::text, title),
          done = COALESCE(${body.done ?? null}::boolean, done)
        WHERE id = ${id}
        RETURNING ${sql.unsafe(columns)}`;
      return row ? c.json(toTask(row)) : c.json({ error: "task not found" }, 404);
    },
  );

  app.delete("/tasks/:id", zValidator("param", idParam, invalid("id")), async (c) => {
    const { id } = c.req.valid("param");
    const rows = await sql`DELETE FROM tasks WHERE id = ${id} RETURNING id`;
    return rows.length > 0 ? c.body(null, 204) : c.json({ error: "task not found" }, 404);
  });

  return app;
}
