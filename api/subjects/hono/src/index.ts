import { SQL } from "bun";
import { createApp } from "./app";
import { migrate } from "./migrate";

const url = process.env.DATABASE_URL;
if (!url) {
  console.error("DATABASE_URL is required");
  process.exit(1);
}
// PROFILE names the bench profile; hono has one, `default` (README, "Profiles").
const profile = process.env.PROFILE ?? "default";
if (profile !== "default") {
  console.error(`PROFILE must be default, not ${profile}`);
  process.exit(1);
}

// Bun.SQL is the runtime's PostgreSQL driver; the pool holds at most 10 connections (api/SPEC.md).
const sql = new SQL({ url, max: 10 });
const applied = await migrate(sql);
console.log(applied.length ? `migrations applied: ${applied.join(", ")}` : "migrations: up to date");

const port = Number(process.env.PORT ?? 8080);
const app = createApp(sql);
const server = Bun.serve({ port, hostname: "0.0.0.0", fetch: app.fetch });
console.log(`tasks-api (${profile}) listening on :${server.port}`);

const shutdown = async () => {
  await server.stop();
  await sql.close();
  process.exit(0);
};
process.on("SIGTERM", shutdown);
process.on("SIGINT", shutdown);
