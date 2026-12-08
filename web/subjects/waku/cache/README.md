# waku (cache)

The part B app of the `waku` subject (`../../../SPEC.md`): Waku 1.0.0-rc.5, the same versions, Dockerfile and
deployment as part A (`../render/`). Waku has two render modes and no cache in its core: a `static` page renders
once at build, a `dynamic` page renders on every request. For a cache, the Waku docs point to `waku-cache`, a
separate package of the Waku organization: this app adds `waku-cache` 0.0.2 with its in-memory store. `/` and
`/static` are static pages; `/isr`, `/tagged` and `/user/cached` are dynamic pages whose content is a cached React
Server Components (RSC) subtree (`cache.rsc`): a hit replays the stored RSC payload and does not wait for
`fetchRows`. The root element and the root layout are static (Waku's default), not dynamic as in part A: they read
nothing from the request.

| Route | Mode in the spec | What this subject does | API used |
|---|---|---|---|
| `GET /health` | none | API route, answers `ok` as `text/plain` | `src/pages/_api/health.ts`, `export const GET` |
| `GET /` | static | prerendered at build into `dist/public/index.html` | `getConfig` → `{ render: 'static' }` |
| `GET /static` | static, rendered at build | prerendered at build (`fetchRows` runs once, in `waku build`) into `dist/public/static/index.html` | `getConfig` → `{ render: 'static' }` |
| `GET /isr` | revalidated every 5 s | dynamic page; its content is one cached subtree with a 5 s time to live (TTL); the first request after expiry renders it again | `cache.rsc(IsrContent, { key: () => ['isr'], ttl: 5_000 })` |
| `GET /tagged` | revalidated on demand, tag `content` | dynamic page; its content is one cached subtree with no TTL, under a key that starts with `content` | `cache.rsc(TaggedContent, { key: () => ['content', 'tagged'] })` |
| `GET /user/cached` | per user, 60 s | dynamic page; reads the `uid` cookie, then renders the user's content as a cached subtree keyed by the user, for 60 s | `getRequest().headers.get('cookie')`, `cache.rsc(UserContent, { key: ({ uid }) => ['user', uid ?? 'guest'], ttl: 60_000 })` |
| `GET /user/live` | none | dynamic page, rendered for every request | `getConfig` → `{ render: 'dynamic' }`, `getRequest()` |
| `POST /publish` | on-demand revalidation | `publish()`, then drops every entry whose key starts with `content`; answers `{"version": n}` | `src/pages/_api/publish.ts`, `export const POST`, `cache.invalidate({ key: ['content'] })` |
| any other path | 404 | `src/pages/404.tsx` in the root layout, status 404 | Waku's `404.tsx` page |

## Deviations from the spec

- **No cache in Waku itself.** Waku's core has no page, data or fetch cache, no ISR and no revalidation API, by design.
  The docs name `waku-cache` as the solution for a cache, and tell an ISR route to become dynamic and wrap its work in
  `waku-cache`. `waku-cache` is a separate, "still-evolving" 0.0.x package; its peer range covers Waku 1.0.0-rc.4 and
  later. Docs: https://waku.gg/guides/explicit-caching, https://waku.gg/guides/migrating-from-nextjs ("Caching, or
  the lack of it"), https://github.com/wakujs/waku-cache/tree/v0.0.2.
- **The cache holds an RSC subtree, not the page.** On a hit, Waku still renders the page's RSC payload around the
  replayed subtree, then the HTML from that payload. A hit skips the 20 ms of `fetchRows` and the subtree's render,
  not the HTML render. Docs: https://waku.gg/guides/explicit-caching ("Cache an RSC subtree").
- **`/isr` expires, it does not serve stale.** The memory store drops an expired entry when it reads it. The first
  request after 5 s renders the content again and waits for it; there is no stale-while-revalidate. Concurrent misses
  on one key share one render (single flight). Docs: https://github.com/wakujs/waku-cache/tree/v0.0.2 ("memoryStore").
- **No tags.** `waku-cache` invalidates by key prefix. The tag `content` is the first part of the key, and
  `POST /publish` invalidates the prefix `['content']`. Docs: https://waku.gg/guides/explicit-caching ("Keys and
  invalidation").
- **Headers.** The app adds no header, and the Waku docs show no `Cache-Control` for a page. Waku's Node.js server
  serves `/` and `/static` as files from `dist/public` with `Last-Modified` and no `Cache-Control`, the dynamic pages
  with no cache header, and the 404 page with `Cache-Control: private, no-store`.
- **The etag of `cache.rsc` is not wired.** The docs' example passes `getEtag` to `getConfig`'s `unstable_getEtag`.
  That only skips re-sending a slot on client-side navigation, and the docs mark it optional. The bench loads each
  page with a full request. Docs: https://waku.gg/guides/explicit-caching ("Etags: skipping unchanged payloads").

## Build and run

```bash
npm ci && npm run build && npm run start          # on the host (waku build, waku start)
docker build -t web-waku-cache .                              # the bench image (web/harness/build.sh)
```

The image is part A's: `waku build`, then `node dist/serve-node.js` on `node:24.23.0-alpine` with `NODE_ENV=production`,
`PORT=8080`, `HOST=0.0.0.0`. Docs: https://waku.gg/guides/docker.
