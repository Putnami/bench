# vike

Part A of the `vike` subject ([web/SPEC.md](../../../SPEC.md)): Vike with `vike-react`, filesystem routing, server rendering
on every request, Vike's production server behind Hono on Node.js 24.

```bash
npm ci && npm run build && npm run prod                                       # on the host (PORT, default 3000)
docker build -t web-vike-render .                                             # the bench image (web/harness/build.sh)
```

## Versions

vike 0.4.271, vike-react 0.6.33, react-streaming 0.4.28, react and react-dom 19.3.1, @vikejs/hono 0.4.1, hono 4.13.23,
vite 8.4.1, @vitejs/plugin-react 6.3.1; srvx 1.0.8 (Vike's built-in production server, a dependency of vike).
Runtime: `node:24.23.0-alpine` (Node.js 24.23.0), `NODE_ENV=production`.

## How it renders

- `pages/+config.ts` extends `vike-react/config` and sets `title: "SSR bench"` (vike-react's head settings; `lang`
  defaults to `en`). `pages/+Layout.tsx` is the root layout.
- `/nested/a/b/c`: `+Layout.tsx` at `pages/nested`, `pages/nested/a` and `pages/nested/a/b`; Vike's `Layout` setting
  is cumulative, so they nest inside the root one.
- `/table/@rows`: `+data.ts` builds the rows on the server and `throw render(404)` (`vike/abort`) outside 1 to 5000;
  `+Page.tsx` reads them with `useData()`. Vike serializes the data into the page for hydration. `pages/_error/+Page.tsx`
  renders `Not found` for unknown routes and the abort.
- `/stream`: `pages/stream/+config.ts` sets `stream: true` for that page only (Vike's default is off, the other pages
  render with `renderToString`). As in vike-react's own streaming example, a Suspense boundary wraps a component that
  reads its data with react-streaming's `useAsync`, which streams the value to the client for hydration.
- `/health`: a Hono route in `+server.ts`, before Vike's page handler (`vike(app)` puts its handler after the routes).
- Default interactivity: vike-react hydrates the whole page, with Vike's client routing (`clientRouting: true`).
- No cache: Vike sends `cache-control: no-store, max-age=0` on pages, and every request runs `+data` and the render.

## Deployment

`+server.ts` follows https://vike.dev/server (`vike(app)` from `@vikejs/hono`; Hono is the first choice there, the
Express and Fastify adapters are marked deprecated, and `vike-node`/`vike-photon` are replaced by `+server`). The image
runs https://vike.dev/self-host: `vike build`, then `node ./dist/server/index.mjs`, with the production dependencies
installed (`npm ci --omit=dev`). `prod.port` reads `PORT`, as Vike's boilerplate does; `prod.hostname` is `0.0.0.0`.
One process.

## Against the spec and the harness

- HTML streaming is off for bots and for requests without a `User-Agent`: react-streaming's default (`isbot-fast`),
  documented at https://vike.dev/stream. Every client of the harness sends a browser `User-Agent`, so it gets
  `/stream` streamed; curl gets it in one piece after the 20 ms.
- Vike loads one entry script and the rest of the client (React, vike-react, the page) through
  `<link rel="modulepreload">` and imports; the parity check and Chromium count them all.
- The image is larger than Next.js's standalone one: vike depends on vite and rolldown at run time through
  `node_modules`. Vike documents `standaloner` to ship only `dist/`; it is optional and not used here.
