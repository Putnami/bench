import { TypeCompiler } from "@sinclair/typebox/compiler";
import type { SQL } from "bun";
import { Elysia, t } from "elysia";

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

// TypeBox's minLength and maxLength count UTF-16 code units; api/SPEC.md counts a title in Unicode code points.
// The schema checks the type and that the title is not empty; titleFits counts the code points after it,
// in the route (POST and PATCH) and in POST /tasks/check.
const TITLE_MAX = 200;
const title = t.String({ minLength: 1 });
const titleFits = (value: string) => [...value].length <= TITLE_MAX;
const TITLE_TOO_LONG = { error: "invalid body", detail: `title must be 1 to ${TITLE_MAX} characters` };
const taskInput = t.Object({ title, done: t.Optional(t.Boolean()) });
const idParams = t.Object({ id: t.String({ format: "uuid" }) });
const notFound = { error: "task not found" };
const columns = "id, title, done, created_at";

// POST /tasks/check validates each item with the schema of POST /tasks, compiled once.
const taskInputCheck = TypeCompiler.Compile(taskInput);

function invalidField(item: unknown): "title" | "done" | undefined {
  if (taskInputCheck.Check(item)) return titleFits((item as { title: string }).title) ? undefined : "title";
  if (taskInputCheck.Errors(item).First()?.path !== "/done") return "title";
  // The schema fails on done only: the title is a string, and its length is checked first, as POST /tasks does.
  return titleFits((item as { title: string }).title) ? "done" : "title";
}

/** The app as Elysia documents it, no plugin added (README, "Profiles"). */
export function createApp(sql: SQL) {
  return new Elysia()
    .onError(({ code, error, set }) => {
      switch (code) {
        case "VALIDATION":
          set.status = 400;
          return { error: `invalid ${error.type}`, detail: error.valueError?.message };
        case "PARSE":
          set.status = 400;
          return { error: "invalid JSON body" };
        case "NOT_FOUND":
          set.status = 404;
          return { error: "route not found" };
        default:
          set.status = 500;
          console.error(error);
          return { error: "internal error" };
      }
    })
    .get("/health", () => ({ status: "ok" }))
    .post(
      "/tasks",
      async ({ body, status }) => {
        if (!titleFits(body.title)) return status(400, TITLE_TOO_LONG);
        const [row]: Row[] = await sql`
          INSERT INTO tasks (title, done) VALUES (${body.title}, ${body.done ?? false})
          RETURNING ${sql.unsafe(columns)}`;
        return status(201, toTask(row as Row));
      },
      { body: taskInput },
    )
    .post(
      "/tasks/check",
      ({ body }) => {
        const rejected: { index: number; field: "title" | "done" }[] = [];
        body.items.forEach((item, index) => {
          const field = invalidField(item);
          if (field) rejected.push({ index, field });
        });
        return { accepted: body.items.length - rejected.length, rejected };
      },
      { body: t.Object({ items: t.Array(t.Unknown()) }) },
    )
    .get(
      "/tasks",
      async ({ query }) => {
        const rows: Row[] = await sql`
          SELECT ${sql.unsafe(columns)} FROM tasks ORDER BY created_at DESC, id DESC LIMIT ${query.limit ?? 20}`;
        return { items: rows.map(toTask) };
      },
      { query: t.Object({ limit: t.Optional(t.Integer({ minimum: 1, maximum: 100 })) }) },
    )
    .get(
      "/tasks/:id",
      async ({ params, status }) => {
        const [row]: Row[] = await sql`SELECT ${sql.unsafe(columns)} FROM tasks WHERE id = ${params.id}`;
        return row ? toTask(row) : status(404, notFound);
      },
      { params: idParams },
    )
    .patch(
      "/tasks/:id",
      async ({ params, body, status }) => {
        if (body.title !== undefined && !titleFits(body.title)) return status(400, TITLE_TOO_LONG);
        const [row]: Row[] = await sql`
          UPDATE tasks SET
            title = COALESCE(${body.title ?? null}::text, title),
            done = COALESCE(${body.done ?? null}::boolean, done)
          WHERE id = ${params.id}
          RETURNING ${sql.unsafe(columns)}`;
        return row ? toTask(row) : status(404, notFound);
      },
      {
        params: idParams,
        body: t.Object(
          { title: t.Optional(title), done: t.Optional(t.Boolean()) },
          { minProperties: 1, additionalProperties: false },
        ),
      },
    )
    .delete(
      "/tasks/:id",
      async ({ params, status }) => {
        const rows = await sql`DELETE FROM tasks WHERE id = ${params.id} RETURNING id`;
        return rows.length > 0 ? new Response(null, { status: 204 }) : status(404, notFound);
      },
      { params: idParams },
    );
}

export type App = ReturnType<typeof createApp>;
