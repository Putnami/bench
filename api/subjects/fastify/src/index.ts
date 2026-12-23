import pg from "pg";
import { createApp } from "./app.js";
import { migrate } from "./migrate.js";
import { parseProfile } from "./profile.js";

const connectionString = process.env.DATABASE_URL;
if (!connectionString) {
  console.error("DATABASE_URL is required");
  process.exit(1);
}
const port = Number(process.env.PORT ?? 8080);
// PROFILE picks the bench profile at start-up; the image is the same (README, "Profiles").
const profile = parseProfile(process.env.PROFILE);

// pg is Node.js's PostgreSQL driver; the pool holds at most 10 connections (api/SPEC.md).
const pool = new pg.Pool({ connectionString, max: 10 });
const applied = await migrate(pool);
console.log(applied.length ? `migrations applied: ${applied.join(", ")}` : "migrations: up to date");

const app = await createApp(pool, profile);
// 0.0.0.0, not Fastify's default 127.0.0.1: a container is reached from outside (Fastify's "Recommendations").
await app.listen({ port, host: "0.0.0.0" });
console.log(`tasks-api (${profile}) listening on :${port}`);

const shutdown = async () => {
  await app.close();
  await pool.end();
  process.exit(0);
};
process.on("SIGTERM", shutdown);
process.on("SIGINT", shutdown);
