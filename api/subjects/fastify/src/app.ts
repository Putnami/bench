import { Ajv, type Options as AjvOptions } from "ajv";
import type { Server } from "node:http";
import Fastify, { type FastifyHttpOptions, type FastifyInstance } from "fastify";
import type pg from "pg";
import type { Profile } from "./profile.js";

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
const notFound = { error: "task not found" };

// The schemas of the routes, JSON Schema as Fastify's "Validation and Serialization" shows. Ajv counts a
// string's length in Unicode code points, as api/SPEC.md does.
const title = { type: "string", minLength: 1, maxLength: 200 } as const;
const done = { type: "boolean" } as const;
const taskInput = { type: "object", required: ["title"], properties: { title, done } } as const;
const taskPatch = {
  type: "object",
  properties: { title, done },
  anyOf: [{ required: ["title"] }, { required: ["done"] }],
} as const;
const idParams = {
  type: "object",
  required: ["id"],
  properties: { id: { type: "string", pattern: "^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$" } },
} as const;
const listQuery = {
  type: "object",
  properties: { limit: { type: "integer", minimum: 1, maximum: 100, default: 20 } },
} as const;
const checkBody = { type: "object", required: ["items"], properties: { items: { type: "array" } } } as const;
// Response schemas: Fastify serializes with them (fast-json-stringify), as its documentation recommends.
const task = {
  type: "object",
  properties: { id: { type: "string" }, title: { type: "string" }, done: { type: "boolean" }, createdAt: { type: "string" } },
} as const;
const error = { type: "object", properties: { error: { type: "string" } } } as const;

// Fastify's baseline Ajv options ("Validation and Serialization", "Validator Compiler"). Ajv coerces types by
// default, so a title 42 would pass as "42" and a done 1 as true, which api/SPEC.md rejects: the body gets
// its own Ajv without coercion, as the same page shows; the query string and the parameters keep coercion.
const baseline: AjvOptions = { coerceTypes: "array", useDefaults: true, removeAdditional: true, addUsedSchema: false, allErrors: false };
const compilers: Record<string, Ajv> = {
  body: new Ajv({ ...baseline, coerceTypes: false }),
  querystring: new Ajv(baseline),
  params: new Ajv(baseline),
  headers: new Ajv(baseline),
};

// POST /tasks/check validates each item with the schema of POST /tasks, compiled once.
const checkItem = compilers.body!.compile(taskInput);

function invalidField(item: unknown): "title" | "done" | undefined {
  if (checkItem(item)) return undefined;
  return checkItem.errors?.[0]?.instancePath === "/done" ? "done" : "title";
}

/**
 * The options of one profile (README, "Profiles"): `default` as Fastify ships; `minimal` turns off the
 * prototype-poisoning checks of the JSON parser and the HEAD routes.
 */
export function serverOptions(profile: Profile): FastifyHttpOptions<Server> {
  return profile === "minimal" ? { onProtoPoisoning: "ignore", onConstructorPoisoning: "ignore", exposeHeadRoutes: false } : {};
}

/** The app of one profile. */
export async function createApp(pool: pg.Pool, profile: Profile): Promise<FastifyInstance> {
  const app = Fastify(serverOptions(profile));
  app.setValidatorCompiler(({ schema, httpPart }) => {
    const ajv = compilers[httpPart ?? "body"];
    if (!ajv) throw new Error(`no validator for ${httpPart}`);
    return ajv.compile(schema);
  });
  app.setNotFoundHandler((_req, reply) => reply.code(404).send({ error: "route not found" }));

  app.get("/health", { schema: { response: { 200: { type: "object", properties: { status: { type: "string" } } } } } }, () => ({
    status: "ok",
  }));

  app.post<{ Body: { title: string; done?: boolean } }>(
    "/tasks",
    { schema: { body: taskInput, response: { 201: task } } },
    async (req, reply) => {
      const { rows } = await pool.query<Row>(`INSERT INTO tasks (title, done) VALUES ($1, $2) RETURNING ${columns}`, [
        req.body.title,
        req.body.done ?? false,
      ]);
      return reply.code(201).send(toTask(rows[0] as Row));
    },
  );

  app.post<{ Body: { items: unknown[] } }>(
    "/tasks/check",
    {
      schema: {
        body: checkBody,
        response: {
          200: {
            type: "object",
            properties: {
              accepted: { type: "integer" },
              rejected: {
                type: "array",
                items: { type: "object", properties: { index: { type: "integer" }, field: { type: "string" } } },
              },
            },
          },
        },
      },
    },
    (req) => {
      const items = req.body.items;
      const rejected: { index: number; field: "title" | "done" }[] = [];
      for (let index = 0; index < items.length; index++) {
        const field = invalidField(items[index]);
        if (field) rejected.push({ index, field });
      }
      return { accepted: items.length - rejected.length, rejected };
    },
  );

  app.get<{ Querystring: { limit: number } }>(
    "/tasks",
    { schema: { querystring: listQuery, response: { 200: { type: "object", properties: { items: { type: "array", items: task } } } } } },
    async (req) => {
      const { rows } = await pool.query<Row>(
        `SELECT ${columns} FROM tasks ORDER BY created_at DESC, id DESC LIMIT $1`,
        [req.query.limit],
      );
      return { items: rows.map(toTask) };
    },
  );

  app.get<{ Params: { id: string } }>(
    "/tasks/:id",
    { schema: { params: idParams, response: { 200: task, 404: error } } },
    async (req, reply) => {
      const { rows } = await pool.query<Row>(`SELECT ${columns} FROM tasks WHERE id = $1`, [req.params.id]);
      const row = rows[0];
      return row ? toTask(row) : reply.code(404).send(notFound);
    },
  );

  app.patch<{ Params: { id: string }; Body: { title?: string; done?: boolean } }>(
    "/tasks/:id",
    { schema: { params: idParams, body: taskPatch, response: { 200: task, 404: error } } },
    async (req, reply) => {
      const { rows } = await pool.query<Row>(
        `UPDATE tasks SET title = COALESCE($2::text, title), done = COALESCE($3::boolean, done)
         WHERE id = $1 RETURNING ${columns}`,
        [req.params.id, req.body.title ?? null, req.body.done ?? null],
      );
      const row = rows[0];
      return row ? toTask(row) : reply.code(404).send(notFound);
    },
  );

  app.delete<{ Params: { id: string } }>("/tasks/:id", { schema: { params: idParams } }, async (req, reply) => {
    const { rowCount } = await pool.query("DELETE FROM tasks WHERE id = $1", [req.params.id]);
    return rowCount ? reply.code(204).send() : reply.code(404).send(notFound);
  });

  return app;
}
