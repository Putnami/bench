// The server of the minimal profile (web/SPEC.md, "Pairs"): the production branch of the official
// custom server template (react-router-templates/node-custom-server), with the request handler and the static
// mounts of react-router-serve, the server of the default profile. Not here: the request log (morgan), the
// compression, the X-Powered-By header and the ETag of the files in build/client (a page pre-rendered at build).
import { createRequestHandler } from "@react-router/express";
import express from "express";

const BUILD_PATH = "./build/server/index.js";
const PORT = Number.parseInt(process.env.PORT || "3000");

const build = await import(BUILD_PATH);
const app = express();

app.disable("x-powered-by");
app.use("/assets", express.static("build/client/assets", { immutable: true, maxAge: "1y" }));
app.use(express.static("build/client", { etag: false }));
app.all("/{*splat}", createRequestHandler({ build, mode: process.env.NODE_ENV }));

const server = app.listen(PORT, () => {
  console.log(`Server is running on http://localhost:${PORT}`);
});
["SIGTERM", "SIGINT"].forEach((signal) => process.once(signal, () => server.close()));
