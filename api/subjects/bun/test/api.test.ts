import { afterAll, beforeAll, beforeEach, describe, expect, test } from "bun:test";
import { SQL } from "bun";
import { createRoutes } from "../src/app";
import { migrate } from "../src/migrate";

const ADMIN_URL = process.env.TEST_ADMIN_URL ?? "postgres://bench:bench@127.0.0.1:55432/tasks_bun?sslmode=disable";
const TEST_DB = "tasks_bun_test";
const TEST_URL = process.env.TEST_DATABASE_URL ?? `postgres://bench:bench@127.0.0.1:55432/${TEST_DB}?sslmode=disable`;

let sql: SQL;
let server: ReturnType<typeof Bun.serve>;
let base: string;

type BodyInput = { body?: unknown; raw?: string };

const MISSING = "00000000-0000-4000-8000-000000000000";

async function call(method: string, path: string, body?: unknown, raw?: string) {
	const res = await fetch(base + path, {
		method,
		headers: { "content-type": "application/json" },
		body: raw ?? (body === undefined ? undefined : JSON.stringify(body)),
	});
	const text = await res.text();
	return { status: res.status, json: text ? JSON.parse(text) : null, text };
}

async function create(title: string) {
	const res = await call("POST", "/tasks", { title });
	expect(res.status).toBe(201);
	return res.json;
}

beforeAll(async () => {
	if (!process.env.TEST_DATABASE_URL) {
		const admin = new SQL(ADMIN_URL);
		const [exists] = await admin`SELECT 1 FROM pg_database WHERE datname = ${TEST_DB}`;
		if (!exists) await admin.unsafe(`CREATE DATABASE ${TEST_DB}`);
		await admin.close();
	}
	sql = new SQL(TEST_URL);
	await sql`DROP TABLE IF EXISTS tasks, schema_migrations`;
	server = Bun.serve({ port: 0, ...createRoutes(sql) });
	base = `http://127.0.0.1:${server.port}`;
});

afterAll(async () => {
	await server?.stop(true);
	await sql?.close();
});

describe("migration", () => {
	test("applies once, then is a no-op", async () => {
		expect(await migrate(sql)).toEqual([1]);
		expect(await migrate(sql)).toEqual([]);
		const cols = await sql`
			SELECT column_name, data_type, column_default FROM information_schema.columns
			WHERE table_name = 'tasks' ORDER BY ordinal_position`;
		expect(cols.map((c: { column_name: string }) => c.column_name)).toEqual(["id", "title", "done", "created_at"]);
	});

	test("concurrent runs serialize on the advisory lock", async () => {
		const results = await Promise.all([migrate(sql), migrate(sql)]);
		expect(results).toEqual([[], []]);
	});
});

describe("api", () => {
	beforeEach(async () => {
		await sql`TRUNCATE tasks`;
	});

	test("GET /health answers ok", async () => {
		const res = await call("GET", "/health");
		expect(res).toMatchObject({ status: 200, json: { status: "ok" } });
	});

	test("POST /tasks creates a task", async () => {
		const res = await call("POST", "/tasks", { title: "buy milk" });
		expect(res.status).toBe(201);
		expect(res.json).toEqual({
			id: expect.stringMatching(/^[0-9a-f-]{36}$/),
			title: "buy milk",
			done: false,
			createdAt: expect.any(String),
		});
		expect(new Date(res.json.createdAt).toISOString()).toBe(res.json.createdAt);
	});

	test("POST /tasks accepts done and a 200-character title", async () => {
		const res = await call("POST", "/tasks", { title: "é".repeat(200), done: true });
		expect(res.status).toBe(201);
		expect(res.json.done).toBe(true);
	});

	test.each([
		["missing title", { body: {} }],
		["empty title", { body: { title: "" } }],
		["title too long", { body: { title: "x".repeat(201) } }],
		["title not a string", { body: { title: 42 } }],
		["done not a boolean", { body: { title: "a", done: "yes" } }],
		["array body", { body: [{ title: "a" }] }],
		["null body", { body: null }],
		["invalid JSON", { raw: "{not json" }],
		["empty body", { raw: "" }],
	] as [string, BodyInput][])("POST /tasks rejects %s with 400", async (_name, input) => {
		const res = await call("POST", "/tasks", "body" in input ? input.body : undefined, input.raw);
		expect(res.status).toBe(400);
		expect(res.json.error).toEqual(expect.any(String));
	});

	test("GET /tasks/{id} returns the task", async () => {
		const task = await create("read");
		const res = await call("GET", `/tasks/${task.id}`);
		expect(res).toMatchObject({ status: 200, json: task });
	});

	test("GET /tasks/{id} answers 404 for an unknown id and 400 for a bad uuid", async () => {
		expect((await call("GET", `/tasks/${MISSING}`)).status).toBe(404);
		expect((await call("GET", "/tasks/not-a-uuid")).status).toBe(400);
	});

	test("GET /tasks lists newest first with default limit 20", async () => {
		for (let i = 0; i < 25; i++) await create(`t${i}`);
		const res = await call("GET", "/tasks");
		expect(res.status).toBe(200);
		expect(res.json.items).toHaveLength(20);
		expect(res.json.items[0].title).toBe("t24");
		expect(res.json.items[19].title).toBe("t5");
	});

	test("GET /tasks honours limit up to 100", async () => {
		for (let i = 0; i < 3; i++) await create(`t${i}`);
		const one = await call("GET", "/tasks?limit=1");
		expect(one.json.items.map((t: { title: string }) => t.title)).toEqual(["t2"]);
		expect((await call("GET", "/tasks?limit=100")).json.items).toHaveLength(3);
	});

	test("GET /tasks returns an empty list", async () => {
		expect(await call("GET", "/tasks")).toMatchObject({ status: 200, json: { items: [] } });
	});

	test.each(["0", "101", "-1", "abc", "1.5", ""])("GET /tasks?limit=%p answers 400", async (limit) => {
		expect((await call("GET", `/tasks?limit=${limit}`)).status).toBe(400);
	});

	test("PATCH /tasks/{id} updates title and done", async () => {
		const task = await create("old");
		const both = await call("PATCH", `/tasks/${task.id}`, { title: "new", done: true });
		expect(both).toMatchObject({ status: 200, json: { ...task, title: "new", done: true } });
		const doneOnly = await call("PATCH", `/tasks/${task.id}`, { done: false });
		expect(doneOnly.json).toEqual({ ...task, title: "new", done: false });
		const titleOnly = await call("PATCH", `/tasks/${task.id}`, { title: "newer" });
		expect(titleOnly.json).toEqual({ ...task, title: "newer", done: false });
	});

	test.each([
		["empty object", { body: {} }],
		["empty title", { body: { title: "" } }],
		["long title", { body: { title: "x".repeat(201) } }],
		["done not a boolean", { body: { done: 1 } }],
		["invalid JSON", { raw: "nope" }],
	] as [string, BodyInput][])("PATCH /tasks/{id} rejects %s with 400", async (_name, input) => {
		const task = await create("keep");
		const res = await call("PATCH", `/tasks/${task.id}`, "body" in input ? input.body : undefined, input.raw);
		expect(res.status).toBe(400);
		expect((await call("GET", `/tasks/${task.id}`)).json).toEqual(task);
	});

	test("PATCH /tasks/{id} answers 404 for an unknown id and 400 for a bad uuid", async () => {
		expect((await call("PATCH", `/tasks/${MISSING}`, { done: true })).status).toBe(404);
		expect((await call("PATCH", "/tasks/123", { done: true })).status).toBe(400);
	});

	test("DELETE /tasks/{id} removes the task", async () => {
		const task = await create("gone");
		const res = await call("DELETE", `/tasks/${task.id}`);
		expect(res.status).toBe(204);
		expect(res.text).toBe("");
		expect((await call("GET", `/tasks/${task.id}`)).status).toBe(404);
		expect((await call("DELETE", `/tasks/${task.id}`)).status).toBe(404);
	});

	test("DELETE /tasks/{id} answers 400 for a bad uuid", async () => {
		expect((await call("DELETE", "/tasks/xyz")).status).toBe(400);
	});

	test("unknown route answers 404 JSON", async () => {
		const res = await call("GET", "/nope");
		expect(res).toMatchObject({ status: 404, json: { error: "not found" } });
	});
});
