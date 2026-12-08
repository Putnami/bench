// The floor of React SSR on Bun: the pages of app.tsx, renderToReadableStream behind Bun.serve, no router,
// no framework. Each page loads client.js, the client bundle, which hydrates it.
import { readFileSync } from "node:fs";
import { renderToReadableStream } from "react-dom/server";
import { route } from "./app";

const client = readFileSync(new URL("./client.js", import.meta.url));

Bun.serve({
  port: Number(process.env.PORT ?? 8080),
  async fetch(req) {
    const pathname = new URL(req.url).pathname;
    if (pathname === "/client.js") return new Response(client, { headers: { "content-type": "text/javascript" } });
    const answer = route(pathname);
    if ("text" in answer) return new Response(answer.text, { headers: { "content-type": "text/plain" } });
    const stream = await renderToReadableStream(answer.page, { bootstrapModules: ["/client.js"] });
    return new Response(stream, { status: answer.status, headers: { "content-type": "text/html; charset=utf-8" } });
  },
});
