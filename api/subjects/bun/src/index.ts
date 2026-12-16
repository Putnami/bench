import { SQL } from "bun";
import { createRoutes } from "./app";
import { migrate } from "./migrate";

const url = process.env.DATABASE_URL;
if (!url) {
	console.error("DATABASE_URL is required, for example postgres://user:pass@host:5432/db?sslmode=disable");
	process.exit(1);
}
const port = Number(process.env.PORT ?? 8080);
// PROFILE names the bench profile; bun has one, `default` (README, "Profiles").
const profile = process.env.PROFILE ?? "default";
if (profile !== "default") {
	console.error(`PROFILE must be default, not ${profile}`);
	process.exit(1);
}

// The pool holds at most 10 connections (api/SPEC.md).
const sql = new SQL({ url, max: 10 });
const applied = await migrate(sql);
console.log(applied.length ? `migrations applied: ${applied.join(", ")}` : "migrations: up to date");

if (process.argv.includes("--migrate-only")) {
	await sql.close();
	process.exit(0);
}

const served = createRoutes(sql);
const server = Bun.serve({ port, ...served });
console.log(`tasks-api (${profile}) listening on :${server.port}`);

const shutdown = async () => {
	await server.stop();
	await sql.close();
	process.exit(0);
};
process.on("SIGTERM", shutdown);
process.on("SIGINT", shutdown);
