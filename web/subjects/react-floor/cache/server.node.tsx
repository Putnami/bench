// The floor of part B on Node.js: the pages and cache of app.tsx, renderToPipeableStream (React's server API
// for Node.js streams) behind node:http. A page renders whole, then goes to the cache, as on Bun.
import { createServer } from "node:http";
import { Writable } from "node:stream";
import type { ReactNode } from "react";
import { renderToPipeableStream } from "react-dom/server";
import { createApp } from "./app";

function renderDocument(node: ReactNode): Promise<string> {
  return new Promise((resolve, reject) => {
    const chunks: Buffer[] = [];
    const sink = new Writable({
      write(chunk: Buffer, _encoding, done) {
        chunks.push(chunk);
        done();
      },
      final(done) {
        resolve(Buffer.concat(chunks).toString("utf8"));
        done();
      },
    });
    const { pipe } = renderToPipeableStream(node, { onAllReady: () => pipe(sink), onShellError: reject });
  });
}

const handle = await createApp(renderDocument);

createServer(async (req, res) => {
  const answer = await handle(req.method ?? "GET", new URL(req.url ?? "/", "http://localhost").pathname, req.headers.cookie);
  // Status and header set, then end with the body: Node.js sends a Content-Length, as Bun does for a string.
  res.statusCode = answer.status;
  res.setHeader("content-type", answer.type);
  res.end(answer.body);
}).listen(Number(process.env.PORT ?? 8080));
