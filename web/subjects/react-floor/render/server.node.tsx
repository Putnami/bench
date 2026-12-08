// The floor of React SSR on Node.js: the pages of app.tsx, renderToPipeableStream (React's server API for
// Node.js streams) behind node:http, no router, no framework. The headers go once the shell is ready, as
// renderToReadableStream resolves on Bun. Each page loads client.js, the client bundle, which hydrates it.
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { renderToPipeableStream } from "react-dom/server";
import { route } from "./app";

const client = readFileSync(new URL("./client.js", import.meta.url));

createServer((req, res) => {
  const pathname = new URL(req.url ?? "/", "http://localhost").pathname;
  if (pathname === "/client.js") {
    res.setHeader("content-type", "text/javascript");
    res.end(client);
    return;
  }
  const answer = route(pathname);
  if ("text" in answer) {
    res.setHeader("content-type", "text/plain");
    res.end(answer.text);
    return;
  }
  const { pipe } = renderToPipeableStream(answer.page, {
    bootstrapModules: ["/client.js"],
    onShellReady() {
      res.writeHead(answer.status, { "content-type": "text/html; charset=utf-8" });
      pipe(res);
    },
    onShellError() {
      res.writeHead(500, { "content-type": "text/plain" }).end("error");
    },
  });
}).listen(Number(process.env.PORT ?? 8080));
