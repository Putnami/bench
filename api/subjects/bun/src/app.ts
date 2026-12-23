import type { BunRequest, SQL } from "bun";
import { invalidField, isUuid, parseCreate, parseLimit, parsePatch } from "./validate";

type Row = { id: string; title: string; done: boolean; created_at: Date };

export type Task = { id: string; title: string; done: boolean; createdAt: string };

const toTask = (r: Row): Task => ({
	id: r.id,
	title: r.title,
	done: r.done,
	createdAt: r.created_at.toISOString(),
});

const error = (status: number, message: string) => Response.json({ error: message }, { status });

const NOT_FOUND = "task not found";
const BAD_ID = "id must be a UUID";

async function readJson(req: Request): Promise<{ ok: true; value: unknown } | { ok: false }> {
	try {
		return { ok: true, value: await req.json() };
	} catch {
		return { ok: false };
	}
}

function isItems(v: unknown): v is { items: unknown[] } {
	return typeof v === "object" && v !== null && Array.isArray((v as { items?: unknown }).items);
}

/** Builds the route table and fallback handler for Bun.serve, bound to one SQL client. */
export function createRoutes(sql: SQL) {
	return {
		routes: {
			"/health": { GET: () => Response.json({ status: "ok" }) },
			"/tasks": {
				GET: async (req: BunRequest<"/tasks">) => {
					const limit = parseLimit(new URL(req.url).searchParams.get("limit"));
					if (!limit.ok) return error(400, limit.error);
					const rows: Row[] = await sql`
						SELECT id, title, done, created_at FROM tasks
						ORDER BY created_at DESC, id DESC LIMIT ${limit.value}
					`;
					return Response.json({ items: rows.map(toTask) });
				},
				POST: async (req: BunRequest<"/tasks">) => {
					const body = await readJson(req);
					if (!body.ok) return error(400, "body must be valid JSON");
					const input = parseCreate(body.value);
					if (!input.ok) return error(400, input.error);
					const [row]: Row[] = await sql`
						INSERT INTO tasks (title, done) VALUES (${input.value.title}, ${input.value.done})
						RETURNING id, title, done, created_at
					`;
					return Response.json(toTask(row as Row), { status: 201 });
				},
			},
			"/tasks/check": {
				POST: async (req: BunRequest<"/tasks/check">) => {
					const body = await readJson(req);
					const items = body.ok && isItems(body.value) ? body.value.items : undefined;
					if (!items) return error(400, 'body must be {"items":[...]}');
					const rejected: { index: number; field: "title" | "done" }[] = [];
					for (let index = 0; index < items.length; index++) {
						const field = invalidField(items[index]);
						if (field) rejected.push({ index, field });
					}
					return Response.json({ accepted: items.length - rejected.length, rejected });
				},
			},
			"/tasks/:id": {
				GET: async (req: BunRequest<"/tasks/:id">) => {
					const { id } = req.params;
					if (!isUuid(id)) return error(400, BAD_ID);
					const [row]: Row[] = await sql`SELECT id, title, done, created_at FROM tasks WHERE id = ${id}`;
					return row ? Response.json(toTask(row)) : error(404, NOT_FOUND);
				},
				PATCH: async (req: BunRequest<"/tasks/:id">) => {
					const { id } = req.params;
					if (!isUuid(id)) return error(400, BAD_ID);
					const body = await readJson(req);
					if (!body.ok) return error(400, "body must be valid JSON");
					const input = parsePatch(body.value);
					if (!input.ok) return error(400, input.error);
					const { title = null, done = null } = input.value;
					const [row]: Row[] = await sql`
						UPDATE tasks SET
							title = COALESCE(${title}::text, title),
							done = COALESCE(${done}::boolean, done)
						WHERE id = ${id}
						RETURNING id, title, done, created_at
					`;
					return row ? Response.json(toTask(row)) : error(404, NOT_FOUND);
				},
				DELETE: async (req: BunRequest<"/tasks/:id">) => {
					const { id } = req.params;
					if (!isUuid(id)) return error(400, BAD_ID);
					const rows = await sql`DELETE FROM tasks WHERE id = ${id} RETURNING id`;
					return rows.length > 0 ? new Response(null, { status: 204 }) : error(404, NOT_FOUND);
				},
			},
		},
		fetch: () => error(404, "not found"),
		error: (err: Error) => {
			console.error(err);
			return error(500, "internal error");
		},
	};
}
