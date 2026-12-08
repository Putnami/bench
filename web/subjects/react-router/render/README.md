# react-router

Part A of the `react-router` subject ([web/SPEC.md](../../../SPEC.md)): React Router in framework mode (the successor of Remix),
server rendering on, routes in `app/routes.ts`, served by `react-router-serve` on Node.js. Started from the official
`default` template (`react-router-templates`), without Tailwind.

| Package | Version |
|---|---|
| `react-router`, `@react-router/node`, `@react-router/serve`, `@react-router/dev` | 8.5.3 |
| `react`, `react-dom` | 19.3.1 |
| `vite` | 8.4.1 |
| `isbot` | 5.2.5 |
| Runtime | Node.js 24.23.0 (`node:24.23.0-alpine`) |

React Router 8 is the current major (the template installs `react-router@*`); v7 is still patched (7.18.x), but new
projects get v8. The framework-mode APIs used here are the same as v7's.

```bash
npm ci && npm run build && PORT=8080 npm run start     # on the host
docker build -t web-react-router-render .                              # the bench image (web/harness/build.sh)
```

## How it renders

- Routes: `app/routes.ts` (route config). `/nested/a/b/c` is three nested routes, `nested` > `a` > `b`, each a layout
  rendering its `<section>` around an `<Outlet />`, with the page `c` inside.
- Data: `/table/:rows` has a route `loader` that builds the rows; out of range or not an integer, it throws
  `data("Not Found", { status: 404 })` (the documented status-code way, a thrown `Response` behaves the same) and the
  root `ErrorBoundary` renders `<h1>Not found</h1>`. Any other URL hits a `*` route that throws the same 404.
- `/stream`: the loader returns `{ entries }` with the promise not awaited; the page renders
  `<Suspense fallback={<p>Loading</p>}><Await resolve={entries}>`, the documented streaming way. React Router's default
  `entry.server` (`renderToPipeableStream`) sends the shell at `onShellReady`, then the list after 20 ms.
- Head: the root route's `meta` export gives the title, rendered by `<Meta />`; `<Links />` and `<Scripts />` as in the
  template; `lang="en"` on `<html>` in the root `Layout`, which also holds the header, `<main>` and footer.
- `/health`: a resource route (a loader, no component), so no document.
- Interactivity: full hydration as the template ships it, `<ScrollRestoration />` included. The page loads the
  client entry and route modules as `<link rel="modulepreload">` plus an inline `<script type="module">` that imports
  them, and inlines the loader data in a stream of `<script>` tags (turbo-stream).
- No cache: React Router has no page or data cache and sends no cache headers; `ssr: true` with no `prerender` list,
  so nothing is generated at build time. Every request runs the loaders and renders.

## Deployment

The official template's Dockerfile (`react-router build`, then `react-router-serve ./build/server/index.js` on
`node:24.23.0-alpine` with production dependencies only). `react-router-serve` is Express 5 with `compression()`,
`express.static` for the assets and `morgan("tiny")` logging each request to stdout; it sets `NODE_ENV=production`
when unset. One change from the template: `CMD` runs `react-router-serve` directly instead of `npm run start` (the
same command), so the container is one Node.js process, not npm plus Node.js.

## Notes for the measures

- The page loads 6 module scripts (9 on `/nested/a/b/c`) through `<link rel="modulepreload">` and an inline module
  script: `entry.client` and React DOM, the router, `root` and the route modules. The parity check and Chromium count
  them all.
- The default `entry.server` waits for every Suspense boundary (`onAllReady`) when `isbot(User-Agent)` matches, and
  `curl/*`, `Python-urllib/*` and `oha/*` all match. Every client of the harness sends a browser `User-Agent`, so it
  gets the stream.
- `react-router-serve` gzips when the request asks for it (`Accept-Encoding`), like Next.js.
- Every request writes a morgan log line to stdout: part of the documented server, kept in `default`.
- The `minimal` profile has neither: `server.js` instead of `react-router-serve` ([../README.md](../README.md#profiles)).
