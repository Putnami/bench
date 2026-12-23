# astro (part B: cache)

The part B app of the `astro` subject (`../../../SPEC.md`), made from the part A app in `../render/`: the same
packages and pins, the same `@astrojs/node` adapter in standalone mode, the same Dockerfile. Part B adds Astro's
route cache with the built-in in-memory provider (`cache: { provider: memoryCache() }`, Astro 7). `/` and `/static`
are prerendered at build. `/isr` and `/tagged` set their cache options with `Astro.cache.set()`, and `POST /publish`
purges the tag `content` with `context.cache.invalidate()`. The counter is a React island hydrated with `client:load`.

Docs: https://docs.astro.build/en/guides/caching/, https://docs.astro.build/en/guides/on-demand-rendering/#server-mode
(`prerender = true`), https://docs.astro.build/en/reference/directives-reference/#clientload,
https://docs.astro.build/en/guides/endpoints/ (`POST` endpoint).

| Route | Mode in the spec | What this subject does | API used |
|---|---|---|---|
| `GET /health` | none | Endpoint, rendered for every request | `export const GET` in `src/pages/health.ts` |
| `GET /` | static | Prerendered at build, served as a file by the standalone server | `export const prerender = true` |
| `GET /static` | static, rendered at build | Prerendered at build (the 20 ms fetch runs at build), served as a file | `export const prerender = true` |
| `GET /isr` | revalidated every 5 s | Route cache: fresh for 5 s, then the stale page is served while a new one renders in the background | `Astro.cache.set({ maxAge: 5, swr: 31536000 })` |
| `GET /tagged` | revalidated on demand, tag `content` | Route cache under the tag `content`, kept until a purge (one year) | `Astro.cache.set({ maxAge: 31536000, tags: ['content'] })` |
| `GET /user/cached` | per user, 60 s | Rendered for every request, as `/user/live` (see the deviation) | `Astro.cache.set(false)` |
| `GET /user/live` | none | Rendered for every request | none |
| `POST /publish` | | Increments the version, purges the entries tagged `content`, answers `{"version": n}` | `export const POST`, `context.cache.invalidate({ tags: ['content'] })` |
| any other path | | `src/pages/404.astro`, status `404` | Astro's custom 404 page |

## Deviations from the spec

- **`/user/cached` is not cached.** Astro's route cache keys an entry on the URL (path and query) only. The memory
  provider ignores the `Cookie` header for `Vary`, and it does not store a response that sends `Vary: Cookie` or
  `Set-Cookie`. So the route cache cannot hold one page per user without serving it to other users. Astro has no data
  cache that a page could use instead (no equivalent of Next.js's `unstable_cache`). The docs opt a personalized page
  out of the cache with `Astro.cache.set(false)`; the page does that and renders for every request.
  Docs: https://docs.astro.build/en/guides/caching/#opting-out-of-caching,
  https://docs.astro.build/en/reference/cache-provider-reference/ ("Cache keys and Vary").
- **`/isr` uses a one-year `swr`.** The route cache has no "revalidate" option: it has `maxAge` and `swr`
  (stale-while-revalidate). `maxAge: 5` with a `swr` window gives ISR: after 5 s, a request gets the stale page and
  starts a new render in the background. The window is one year, so a stale page is served whatever the idle time,
  as ISR does. Under the bench's load any window of 1 s or more behaves the same.
  Docs: https://docs.astro.build/en/guides/caching/#setting-cache-options
- **`/tagged` uses a one-year `maxAge`.** The memory provider stores a response only when it has a `maxAge` above 0;
  tags alone do not cache. One year stands for "until a purge".
  Docs: https://docs.astro.build/en/guides/caching/#invalidating-cache-entries

## Notes for a fair comparison

- **Headers.** On a route cache response, Astro removes `CDN-Cache-Control` and `Cache-Tag` and adds
  `X-Astro-Cache: HIT`, `MISS` or `STALE`. It sends no `Cache-Control`. The prerendered pages get the standalone
  server's static file headers (`Cache-Control: public, max-age=0`, `ETag`, `Last-Modified`).
- **Origin check.** Astro's default `security.checkOrigin` answers `403` to a `POST` with no body type or a form
  body type when its `Origin` header is not the server's own origin (`http://localhost:<PORT>`, because no
  `security.allowedDomains` is set) and it has no `Sec-Fetch-Site: same-origin`. A `POST /publish` without an
  `Origin` header passes. The default is kept.
- **One process.** The memory provider holds its entries in the server's process, and `POST /publish` purges them there.
  With several instances, each one holds its own copy, and a purge on one does not clear the others: `/tagged` measures
  one instance ([web/SPEC.md](../../../SPEC.md), part B, "One process").
- **Hits and background renders.** Under load, the CPU per request of `/isr` holds the hits and the background renders.
  `fetches_per_request` counts those renders; `/tagged` is the same cache on hits alone.
- **No request coalescing.** On a miss (the first request, or the first after a purge), every concurrent request
  renders the page. During the `swr` window, every request that gets the stale page starts its own background
  render until one of them stores the new page.
- **Dev mode.** The route cache is off in `astro dev`; build and run the server to see it.

## Build and run

```bash
npm ci && npm run build && NODE_ENV=production PORT=8080 node ./dist/server/entry.mjs   # on the host
docker build -t web-astro-cache .                                                     # the bench image (web/harness/build.sh)
```
