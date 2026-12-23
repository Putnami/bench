# tanstack-start

Part A of the `tanstack-start` subject ([web/SPEC.md](../../../SPEC.md)): TanStack Start with TanStack Router file routes,
streaming SSR with full-page hydration, built with Vite and deployed the way the hosting guide documents for
Node.js: the Nitro Vite plugin (`node-server` preset), `node .output/server/index.mjs` on `node:24.24.0-alpine`.

```bash
npm ci && npm run build && PORT=8080 npm run start                                     # on the host
docker build -t web-tanstack-start-render .                                            # the bench image (web/harness/build.sh)
```

## Versions

| Package | Version |
|---|---|
| `@tanstack/react-start` | 1.170.1 (`@tanstack/start-plugin-core` 1.173.1, `@tanstack/react-start-server` 1.167.53) |
| `@tanstack/react-router` | 1.171.0 (`@tanstack/router-core` 1.172.0) |
| `nitro` | 3.0.261211-rc (the `latest` tag; h3 2.1.1, srvx 1.0.10) |
| `vite` / `@vitejs/plugin-react` | 8.4.4 / 6.3.1 |
| `react` / `react-dom` | 19.3.1 |
| Runtime | Node.js 24.24.0 (`node:24.24.0-alpine`) |

## How it renders

- `src/routes/__root.tsx`: the root route, the document shape of the "build from scratch" guide (`<HeadContent />`,
  `<Scripts />`), the shared header, `<main>` around `<Outlet />`, footer. The title comes from the root route's
  `head` option (`meta: [{ title: "SSR bench" }]`). Its `notFoundComponent` renders `<h1>Not found</h1>`.
- `/health`: a server route (`server.handlers.GET` in `src/routes/health.ts`), no layout, no render.
- `/table/$rows`: a route `loader` builds the rows and throws `notFound()` outside 1..5000, which answers `404`.
  The loader runs on the server for the request; its data is serialized into the page (seroval) for hydration.
- `/nested/a/b/c`: three layout routes, `nested/route.tsx`, `nested/a/route.tsx`, `nested/a/b/route.tsx`, each
  around an `<Outlet />`, and the leaf `nested/a/b/c.tsx`.
- `/stream`: the loader returns the 20 ms promise unawaited (deferred data); the page reads it with `<Await>` inside
  `<Suspense fallback={<p>Loading</p>}>`. The shell with `<h1>Stream</h1>` goes out at once, the
  list and the promise's value follow when it resolves.
- Every request renders: TanStack Start creates a router per request (`getRouter`), prerendering is off by default
  and not enabled, and Nitro has no route rules and no cache configured. Checked with a log in the table loader
  (removed): two requests, two loader runs.

## Deviations and things to know when comparing

- Bot user agents get no streaming. TanStack Router's `renderRouterToStream` runs `isbot()` on the `User-Agent` and,
  for a bot, holds the response until every Suspense boundary resolves. `curl`, `python-urllib`, `oha` and `wrk`
  user agents count as bots. Every client of the harness sends a browser `User-Agent`, so it sees the streamed page.
- `createRouter({ routeTree })` without `scrollRestoration: true`: the build-from-scratch guide sets it, but it is not
  the router's default and it adds an inline script to every page.
- No compression: Nitro's node server does not compress responses.
- The srvx `FastResponse` swap the hosting guide offers as a "performance tip" is not applied: it is opt-in.
- TanStack Start `modulepreload`s each matched route's chunk; the parity check and Chromium count them with the scripts.
- Nitro 3 is a release candidate; it is the version the hosting guide's `npm install nitro` installs.
