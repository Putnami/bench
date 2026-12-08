# vike (part B)

Part B of the `vike` subject ([web/SPEC.md](../../../SPEC.md)): the part A app (Vike with `vike-react`, Vike's production
server behind Hono, the same versions and the same deployment) with the cache pages. Vike has no server cache: "Vike
does not cache, by design" (https://vike.dev/nextjs#caching). What its documentation offers is pre-rendering at build,
per page (https://vike.dev/pre-rendering#partial). So `/` and `/static` are pre-rendered, and the other pages render on
every request.

| Route | Mode in the spec | What this subject does | API used |
|---|---|---|---|
| `GET /health` | none | Hono route, body `ok` | `app.get` in `+server.ts` |
| `GET /` | static | pre-rendered at build to `dist/client/index.html`; the server sends the file | `prerender: true` in `pages/index/+config.ts`; the server's static files (`static: true`, the default) |
| `GET /static` | static, rendered at build | pre-rendered at build to `dist/client/static/index.html`; `+data` runs once, at build; the server sends the file | `prerender: true` in `pages/static/+config.ts`, `+data`; the server's static files |
| `GET /isr` | revalidated every 5 s | renders on every request: Vike has no ISR on its own server | `+data` |
| `GET /tagged` | revalidated on demand, tag `content` | renders on every request: Vike has no server cache and no tags | `+data` |
| `GET /user/cached` | per user, 60 s | renders on every request, as `/user/live`: Vike has no server cache | `+data`, `pageContext.headers.cookie` |
| `GET /user/live` | none | renders on every request | `+data`, `pageContext.headers.cookie` |
| `POST /publish` | | `publish()`, then answers `{"version": n}`; there is no cache to revalidate | `app.post` in `+server.ts` |
| any other path | | 404, `pages/_error/+Page.tsx` in the layout | Vike's error page |

Vike's production server (srvx) serves `dist/client/` before the Hono app (https://vike.dev/server, `prod.static`). So a
pre-rendered page is a static file: it has an `ETag` and a `Last-Modified` header, no `Cache-Control`, and a conditional
request gets `304`. The pages that render send Vike's default `cache-control: no-store, max-age=0`. srvx also compresses
static files of 1 KiB or more (brotli) for a browser. The `minimal` profile sends pre-rendered pages without `ETag` and
without compression ([../README.md](../README.md#profiles)).

## Deviations from the spec

- **`/isr` renders on every request.** Vike documents Incremental Static Regeneration only on Vercel, with the
  `vercel.isr` setting and Vercel's cache (https://vike.dev/vercel#isr). Its own server has no ISR
  (https://vike.dev/nextjs). The page is always fresh, and every request waits the 20 ms of `fetchRows`.
- **`/tagged` renders on every request, and `POST /publish` revalidates nothing.** Vike has no server cache and no tags
  (https://vike.dev/nextjs#caching). The first request after a publish shows the new version.
- **`/user/cached` renders on every request.** Vike has no server cache. It is the same page as `/user/live`, so a user
  never gets the page of another user.
- **The headers are Vike's defaults.** The Vike docs name the HTTP `Cache-Control` header for a browser or a CDN cache
  (https://vike.dev/nextjs), but show no value for these modes. Vike's `cacheControl` setting only changes that header,
  and no doc page shows it. The pages send the headers Vike sends; this subject adds none.

## Build and run

```bash
npm ci && npm run build && npm run prod      # on the host (PORT, default 3000)
docker build -t web-vike-cache .             # the bench image (web/harness/build.sh)
```
