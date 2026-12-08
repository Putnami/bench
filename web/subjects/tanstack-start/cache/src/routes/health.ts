import { createFileRoute } from "@tanstack/react-router";

// A server route: no layout, no render.
export const Route = createFileRoute("/health")({
  server: {
    handlers: {
      GET: () => new Response("ok", { headers: { "content-type": "text/plain" } }),
    },
  },
});
