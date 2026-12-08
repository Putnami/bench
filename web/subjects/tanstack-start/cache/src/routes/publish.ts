import { createFileRoute } from "@tanstack/react-router";
import { publish } from "../lib/content";

// A server route. The ISR guide's on-demand revalidation purges the page at the CDN here; this
// deployment has no CDN and TanStack Start has no server cache, so there is nothing to purge:
// the next request to /tagged renders the new version.
export const Route = createFileRoute("/publish")({
  server: {
    handlers: {
      POST: () => Response.json({ version: publish() }),
    },
  },
});
