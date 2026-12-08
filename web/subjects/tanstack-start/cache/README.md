# tanstack-start (part B)

Part B of the `tanstack-start` subject (`../../../SPEC.md`, "Part B: the cache against the cache"), with the versions,
the build and the deployment of part A (`../render/`): TanStack Start 1.170.1, the Nitro Vite plugin
3.0.261103-rc, `node .output/server/index.mjs`. TanStack Start has no server cache. Its documentation offers static
prerendering at build and, for ISR, `Cache-Control` headers that a CDN acts on, with on-demand revalidation through
the CDN's purge API. So `/` and `/static` are prerendered at build, and the other pages send the headers the ISR guide
shows for their mode. Each page reads its data through a server function (`createServerFn`) that a route `loader`
calls. With no CDN, every page renders on every request: Nitro does not serve the prerendered files (see below).

| Route | Mode in the spec | What this subject does | API used |
|---|---|---|---|
| `GET /health` | none | answers `ok`, no render | server route (`server.handlers.GET`) |
| `GET /` | static | prerendered at build; the server renders it on every request | `prerender` and `pages` options of `tanstackStart()` |
| `GET /static` | static, rendered at build | prerendered at build; the server renders it on every request | `prerender` and `pages` options of `tanstackStart()` |
| `GET /isr` | revalidated every 5 s | renders on every request; sends `Cache-Control: public, max-age=5, s-maxage=5, stale-while-revalidate=86400` | route `headers` option |
| `GET /tagged` | revalidated on demand, tag `content` | renders on every request; sends `Cache-Control: public, max-age=0, s-maxage=31536000` | route `headers` option |
| `GET /user/cached` | per user, 60 s | renders on every request; sends `Cache-Control: private, max-age=60` | route `headers` option |
| `GET /user/live` | none | renders on every request, default headers | route `loader` |
| `POST /publish` | | increments the version; nothing to purge | server route (`server.handlers.POST`) |

## Deviations from the spec

- **`/` and `/static` render on every request.** Static prerendering
  (https://tanstack.com/start/latest/docs/framework/react/guide/static-prerendering) writes `index.html` and
  `static/index.html` to `.output/public` at build. Nitro does not serve them: Start prerenders after Nitro has built
  its list of public files, so the server renders these pages as if they had no file. This is an open bug,
  https://github.com/TanStack/router/issues/7473 (root cause in https://github.com/TanStack/router/issues/7479).
  The configuration lists the two pages and turns off automatic discovery and link crawling, because the layout links
  to `/user/cached`, which must never be a file.
- **No server cache for `/isr`, `/tagged` and `/user/cached`.** TanStack Start's ISR is HTTP caching at a CDN: "Cache
  headers control how long CDNs cache the HTML". The bench has no CDN, so the server renders these pages for every
  request and waits the 20 ms of `fetchRows` each time. The headers are the ones the ISR guide shows: the time-based
  pattern with 5 s for `/isr`, the "User-Specific Pages" pattern for `/user/cached`
  (https://tanstack.com/start/latest/docs/framework/react/guide/isr). For `/tagged` the guide shows no header; the
  page sends the guide's directives for a page that a CDN keeps until a purge (`s-maxage`) and a browser does not keep.
- **No tags, and `POST /publish` purges nothing.** The ISR guide's on-demand revalidation is a server route that calls
  the CDN's purge API. With no CDN and no server cache, `/tagged` shows the new version from the first request after
  the publish.
- **No Nitro route rules and no Nitro prerender.** Nitro, the server of the documented Node.js deployment, has route
  rules with an in-process cache (`cache`, `swr`, `isr`: https://nitro.build/docs/routing#route-rules) and its own
  prerenderer. No TanStack Start page uses them: the hosting guide links to Nitro only to install its Vite plugin
  (https://tanstack.com/start/latest/docs/framework/react/guide/hosting#nitro), and the ISR guide and the comparison
  with Next.js describe caching as HTTP headers and the host's own options
  (https://tanstack.com/start/latest/docs/framework/react/start-vs-nextjs#caching).
- **The router's loader cache is not a server cache.** `staleTime` and `gcTime` keep loader data in the browser, for
  client-side navigation. TanStack Start creates a router for each request on the server.

## Things to know when comparing

- `GET /publish` and `POST /health` answer `200` with the layout and an empty page: a server route without a handler
  for the method falls through to the router, as in part A.
- Bot user agents get no streaming (part A README). No part B page has a Suspense boundary, so it changes nothing here.

```bash
npm ci && npm run build && PORT=8080 npm run start                                     # on the host
docker build -t web-tanstack-start-cache .                                             # the bench image (web/harness/build.sh)
```
