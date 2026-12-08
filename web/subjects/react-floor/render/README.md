# react-floor

Part A of the floor of the `web` bench ([web/SPEC.md](../../../SPEC.md)): the pages of `app.tsx`, routes matched by hand, hydrated on
the client by `client.tsx`, which `bun build` bundles into `client.js`. `server.tsx` serves them on Bun (`renderToReadableStream`, `Bun.serve`), `server.node.tsx` on Node.js
(`renderToPipeableStream`, `node:http`). It shows what React SSR costs on each runtime before any framework; not a
framework to compare against.

```bash
bun install && bun server.tsx
docker build --target bun -t web-react-floor-render .        # the bench image on Bun (web/harness/build.sh)
docker build --target node -t web-react-floor-node-render .  # the bench image on Node.js
```
