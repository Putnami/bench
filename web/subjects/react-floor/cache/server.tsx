// The floor of part B on Bun: the pages and cache of app.tsx, renderToReadableStream behind Bun.serve.
import type { ReactNode } from "react";
import { renderToReadableStream } from "react-dom/server";
import { createApp } from "./app";

async function renderDocument(node: ReactNode): Promise<string> {
  const stream = await renderToReadableStream(node);
  await stream.allReady;
  return new Response(stream).text();
}

const handle = await createApp(renderDocument);

Bun.serve({
  port: Number(process.env.PORT ?? 8080),
  async fetch(req) {
    const answer = await handle(req.method, new URL(req.url).pathname, req.headers.get("cookie"));
    return new Response(answer.body, { status: answer.status, headers: { "content-type": answer.type } });
  },
});
