import express, { type ErrorRequestHandler, type Express, type Request, type Response } from "express";
import type pg from "pg";
import type { Profile } from "./profile.js";
import { invalidField, isUuid, parseCreate, parseLimit, parsePatch } from "./validate.js";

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

const columns = "id, title, done, created_at";
const NOT_FOUND = "task not found";
const BAD_ID = "id must be a UUID";

const fail = (res: Response, status: number, error: string) => {
  res.status(status).json({ error });
};

function isItems(v: unknown): v is { items: unknown[] } {
  return typeof v === "object" && v !== null && Array.isArray((v as { items?: unknown }).items);
}

/** The query parameter limit as one string, or null when absent; a repeated one fails parseLimit. */
function limitOf(req: Request): string | null {
  const raw = req.query.limit;
  if (raw === undefined) return null;
  return typeof raw === "string" ? raw : "";
}

/** A body-parser error (400 bad JSON, 413 too large) keeps its status; any other error is a 500. JSON, no stack. */
const errors: ErrorRequestHandler = (err, _req, res, _next) => {
  const status = typeof err?.status === "number" && err.status >= 400 && err.status < 500 ? err.status : 500;
  if (status === 500) console.error(err);
  fail(res, status, status === 500 ? "internal error" : String(err.message));
};

/**
 * The app of one profile (README, "Profiles"): `default` as Express documents it; `minimal` turns off the ETag
 * and X-Powered-By.
 */
export function createApp(pool: pg.Pool, profile: Profile): Express {
  const app = express();
  if (profile === "minimal") {
    app.set("etag", false);
    app.disable("x-powered-by");
  }
  app.use(express.json());

  app.get("/health", (_req, res) => {
    res.json({ status: "ok" });
  });

  app.post("/tasks", async (req, res) => {
    const input = parseCreate(req.body);
    if (!input.ok) return fail(res, 400, input.error);
    const { rows } = await pool.query<Row>(`INSERT INTO tasks (title, done) VALUES ($1, $2) RETURNING ${columns}`, [
      input.value.title,
      input.value.done,
    ]);
    res.status(201).json(toTask(rows[0] as Row));
  });

  app.post("/tasks/check", (req, res) => {
    if (!isItems(req.body)) return fail(res, 400, 'body must be {"items":[...]}');
    const items = req.body.items;
    const rejected: { index: number; field: "title" | "done" }[] = [];
    for (let index = 0; index < items.length; index++) {
      const field = invalidField(items[index]);
      if (field) rejected.push({ index, field });
    }
    res.json({ accepted: items.length - rejected.length, rejected });
  });

  app.get("/tasks", async (req, res) => {
    const limit = parseLimit(limitOf(req));
    if (!limit.ok) return fail(res, 400, limit.error);
    const { rows } = await pool.query<Row>(
      `SELECT ${columns} FROM tasks ORDER BY created_at DESC, id DESC LIMIT $1`,
      [limit.value],
    );
    res.json({ items: rows.map(toTask) });
  });

  app.get("/tasks/:id", async (req, res) => {
    const { id } = req.params;
    if (!isUuid(id)) return fail(res, 400, BAD_ID);
    const { rows } = await pool.query<Row>(`SELECT ${columns} FROM tasks WHERE id = $1`, [id]);
    const row = rows[0];
    if (!row) return fail(res, 404, NOT_FOUND);
    res.json(toTask(row));
  });

  app.patch("/tasks/:id", async (req, res) => {
    const { id } = req.params;
    if (!isUuid(id)) return fail(res, 400, BAD_ID);
    const input = parsePatch(req.body);
    if (!input.ok) return fail(res, 400, input.error);
    const { title = null, done = null } = input.value;
    const { rows } = await pool.query<Row>(
      `UPDATE tasks SET title = COALESCE($2::text, title), done = COALESCE($3::boolean, done)
       WHERE id = $1 RETURNING ${columns}`,
      [id, title, done],
    );
    const row = rows[0];
    if (!row) return fail(res, 404, NOT_FOUND);
    res.json(toTask(row));
  });

  app.delete("/tasks/:id", async (req, res) => {
    const { id } = req.params;
    if (!isUuid(id)) return fail(res, 400, BAD_ID);
    const { rowCount } = await pool.query("DELETE FROM tasks WHERE id = $1", [id]);
    if (!rowCount) return fail(res, 404, NOT_FOUND);
    res.status(204).end();
  });

  // An unknown path gets Express's own 404; Express answers OPTIONS on a known path with Allow by itself.
  app.use(errors);
  return app;
}
