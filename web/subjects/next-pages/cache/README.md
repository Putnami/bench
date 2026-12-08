# next-pages

Part B of the `next-pages` subject ([web/SPEC.md](../../../SPEC.md)): the same Next.js, React, Node.js and
`Dockerfile` as `../render`, with the Pages Router's own cache, Incremental Static Regeneration (ISR: a page prerendered
at build that Next.js regenerates after a time or on demand). The ISR cache is the default one: an in-memory store in
the process (50 MB, `cacheMaxMemorySize`), which also writes each page to `.next/server/route-cache/`. Every page
hydrates whole, so its props, the rows included, also travel in `__NEXT_DATA__`.

| Route | Mode in the spec | What this subject does | API used |
|---|---|---|---|
| `GET /health` | none | API route `pages/api/health.ts`, reached through a rewrite | `rewrites()`, API route |
| `GET /` | static | Prerendered at build: the page has no data fetching method | Automatic Static Optimization |
| `GET /static` | static, rendered at build | Prerendered at build with its 1000 rows | `getStaticProps` |
| `GET /isr` | revalidated every 5 s | Prerendered at build; after 5 s, one request gets the stale page and starts a regeneration in the background | `getStaticProps` with `revalidate: 5` |
| `GET /tagged` | revalidated on demand, tag `content` | Prerendered at build, no revalidate time; `POST /publish` regenerates the path `/tagged` | `getStaticProps`, `res.revalidate("/tagged")` |
| `GET /user/cached` | per user, 60 s | Renders for every request, like `/user/live` (no cache, see below) | `getServerSideProps` |
| `GET /user/live` | none | Renders for every request | `getServerSideProps` |
| `POST /publish` | | API route `pages/api/publish.ts`, reached through a rewrite: `publish()`, then `await res.revalidate("/tagged")`, then `{"version": n}`; other methods get 405 | `rewrites()`, API route, `res.revalidate` |
| any other path | | `pages/404.tsx`, prerendered at build | custom 404 page |

Next.js sends its default headers: `Cache-Control: s-maxage=31536000` on `/static` and `/tagged`,
`s-maxage=5, stale-while-revalidate=31535995` on `/isr`, `private, no-cache, no-store, max-age=0, must-revalidate` on
the user pages, `x-nextjs-cache` (`HIT`, `STALE` or `MISS`) on ISR pages, and an `ETag` on every page. The `minimal`
profile sends no `ETag` and no `X-Powered-By` ([../README.md](../README.md#profiles)).

## Deviations from the spec

- **`/tagged` is revalidated by path, not by tag.** The Pages Router has no cache tags. On-demand ISR regenerates one
  path: `res.revalidate("/tagged")` runs `getStaticProps` again and resolves when the new page is in the cache, so the
  first `GET /tagged` after `POST /publish` shows the new version. With more pages per tag, `/publish` would list each
  path. Doc: https://nextjs.org/docs/pages/guides/incremental-static-regeneration (section "On-demand validation with
  `res.revalidate()`").
- **`/user/cached` has no cache.** The Pages Router has no data cache, and ISR keeps one page per path for every user,
  so it cannot hold a page per user. The docs send pages built from "personalized user data" to `getServerSideProps`,
  which renders for every request. The docs' other offer, a `Cache-Control` header for a CDN
  (`public, s-maxage=10, stale-while-revalidate=59`), is a shared cache: it would serve one user's page to another, so
  this subject does not set it. Next.js sends its default `Cache-Control: private, no-cache, no-store, max-age=0,
  must-revalidate`. `/user/cached` and `/user/live` are the same page. Doc:
  https://nextjs.org/docs/pages/building-your-application/data-fetching/get-server-side-props.
- **`/health` and `/publish` go through rewrites.** Pages Router API routes live under `/api`, so `next.config.ts` maps
  `/health` to `/api/health` and `/publish` to `/api/publish`. Each request to them adds one route match. Docs:
  https://nextjs.org/docs/pages/building-your-application/routing/api-routes and
  https://nextjs.org/docs/pages/api-reference/config/next-config-js/rewrites.

Other docs used: https://nextjs.org/docs/pages/building-your-application/data-fetching/get-static-props,
https://nextjs.org/docs/pages/building-your-application/rendering/automatic-static-optimization.

## Build and run

```bash
npm ci && npm run build                                                       # on the host
cp -r .next/static .next/standalone/.next/static                              # what the Dockerfile copies
NODE_ENV=production PORT=8080 HOSTNAME=0.0.0.0 node .next/standalone/server.js
docker build -t web-next-pages-cache .   # the bench image (web/harness/build.sh)
docker run --rm -p 8080:8080 web-next-pages-cache       # runs `node server.js`
```
