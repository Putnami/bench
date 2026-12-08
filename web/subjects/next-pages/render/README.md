# next-pages

Part A of the `next-pages` subject ([web/SPEC.md](../../../SPEC.md)): the same Next.js as `../../next`, with the Pages Router
instead of the App Router. Standalone output on Node.js.

| | Version |
|---|---|
| next | 16.5.0 (the same as `../next`), Turbopack build (the Next.js 16 default) |
| react, react-dom | 19.3.1: the Pages Router renders with the installed React, not the canary that Next.js vendors for the App Router |
| Node.js | 24, `node:24.23.0-alpine` |

```bash
npm ci && npm run build && npm run start                                                   # on the host
docker build -t web-next-pages-render .   # the bench image (web/harness/build.sh)
docker run --rm -p 8080:8080 web-next-pages-render       # runs `node server.js`
```

## How it renders

Written the way the Pages Router docs show:

- `pages/` directory, one file per route; `pages/table/[rows].tsx` is the dynamic route.
- `getServerSideProps` on every page, so no page is statically optimized: each request runs it and renders
  (`next build` lists every route as `ƒ`; only the built-in `/404` error page is prerendered). Next.js answers these pages
  with `Cache-Control: private, no-cache, no-store`. No cache to disable.
- `/table/[rows]` builds the rows in `getServerSideProps` and returns `{ notFound: true }` outside 1 to 5000
  (`/table/0`, `/table/5001`, `/table/abc` answer 404). The rows reach the client in `__NEXT_DATA__`, as the Pages Router
  hydrates the page from its props.
- `_app.tsx` is the root layout (header, `main`, footer) and sets the title with `next/head`; `_document.tsx` only sets
  `<Html lang="en">`, as the `create-next-app` Pages template does. It has no `getInitialProps`.
- Nested layouts: the Pages Router has no layout files, so `/nested/a/b/c` uses the docs' per-page layout pattern
  (`Page.getLayout`, applied in `_app.tsx`), composing the three levels from `components/nested-layouts.tsx`.
- Full-page hydration with the Pages Router client.

## Deviations from the spec

- **`/stream` does not stream.** The Pages Router renders the page body to a string after React's `allReady`
  (`next/dist/server/render.js`, `renderShell` then `await stream.allReady`), and its only server data API,
  `getServerSideProps`, resolves before rendering starts. A Suspense boundary around server data cannot flush its fallback
  first. The closest documented way is used: `getServerSideProps` awaits the 20 ms list, then the page renders whole, without
  the Suspense boundary or the `Loading` fallback. The visible text is the same (the parity check drops `Loading`), but the
  first byte arrives after the 20 ms, and the time to first byte equals the time to last byte. Its timing on
  `/stream` measures the Pages Router's model, not streaming. Client-side Suspense (fetching the list in the browser) was
  not used: the list would then be missing from the server HTML.
- **`/health`** is an API route, `pages/api/health.ts`, served at `/health` through a `rewrites()` entry in `next.config.ts`:
  Pages Router API routes live under `/api`. The rewrite adds one route match to each `/health` request.

## Fairness notes

- Production build, `NODE_ENV=production`, `node server.js` from `output: "standalone"`, the deployment the Next.js docs
  describe for Docker. The same `Dockerfile` as `../../next/render`.
- In `default`, Next.js defaults are left on: `generateEtags` hashes every whole page body into an `ETag` (the App
  Router in `../../next` streams and sends none), and the `X-Powered-By` header. The ETag hash is a per-request cost of
  the Pages Router's default, kept as shipped. The `minimal` profile turns both off, and the compression
  ([../README.md](../README.md#profiles)).
