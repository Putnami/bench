// https://vike.dev/server: Hono, the adapter Vike's docs put first (Express and Fastify are marked deprecated there).
import { Hono } from "hono";
import vike from "@vikejs/hono";
import type { Server } from "vike/types";
import { publish } from "./lib/content";

const app = new Hono();
vike(app); // Vike's middlewares first; its page handler runs after the routes below.

app.get("/health", (c) => c.text("ok"));

// Vike has no server cache to revalidate (https://vike.dev/nextjs#caching): /tagged renders on every
// request, so the next request shows the new version.
app.post("/publish", (c) => c.json({ version: publish() }));

const port = process.env.PORT ? Number.parseInt(process.env.PORT, 10) : 3000;

// The minimal profile (web/SPEC.md, "Pairs"): Vike's static file server off (`prod.static: false`, https://vike.dev/server),
// and the same srvx static middleware added back without compression and without ETag. The image runs from /app.
const minimal = process.env.PROFILE === "minimal";
// Loaded in minimal only, so the default profile starts as shipped.
const minimalStatic = minimal
  ? {
      static: false,
      middleware: [(await import("srvx/static")).staticMiddleware({ dir: "dist/client", compress: false, etag: false })],
    }
  : {};

export default {
  fetch: app.fetch,
  prod: { port, hostname: "0.0.0.0", ...minimalStatic },
} satisfies Server;
