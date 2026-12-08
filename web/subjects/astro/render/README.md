# astro

Part A of the `astro` subject ([web/SPEC.md](../../../SPEC.md)): Astro with the `@astrojs/react` integration and the
`@astrojs/node` adapter in standalone mode, `output: 'server'`, on Node.js.

```bash
npm ci && npm run build && NODE_ENV=production PORT=8080 node ./dist/server/entry.mjs   # on the host
docker build -t web-astro-render .                                                    # the bench image (web/harness/build.sh)
```

## Versions

| Package | Version |
|---|---|
| `astro` | 7.4.14 (Vite 8.4.0) |
| `@astrojs/react` | 7.1.9 (`@astrojs/react-renderer` 0.1.3, `@vitejs/plugin-react` 6.3.0) |
| `@astrojs/node` | 11.1.15 |
| `react`, `react-dom` | 19.3.1 (the installed copy: Astro does not vendor React) |
| Node.js | 24.23.0 (`node:24.23.0-alpine`) |

## How it renders

- `astro.config.mjs`: `output: 'server'`, `adapter: node({ mode: 'standalone' })`, `integrations: [react()]`.
  Every page is rendered on demand; no page sets `prerender`. No `cache` provider is configured, so Astro's
  route cache (`Astro.cache`, Astro 7) is off: every request renders.
- Routing: Astro's file routes in `src/pages/`. `/health` is an endpoint (`health.ts`, a `GET` that returns `ok`).
- Layouts: `.astro` layouts in `src/layouts/`. `Layout.astro` is the root shell (`<html lang="en">`, the `<title>`
  in its `<head>`, Astro's way: there is no head API beyond the layout's markup), header, `<main>` with a `<slot />`,
  footer. Astro has no file-based nested layouts: the three levels are layouts that nest by composition, as the docs
  show ("Nesting Layouts"): `NestedLayout.astro` (level 1, `/nested`) wraps `Layout`, `NestedALayout.astro`
  (level 2) wraps it, `NestedABLayout.astro` (level 3) wraps that, and `pages/nested/a/b/c.astro` uses the last one.
- Page content is rendered by React components (`src/components/*.tsx`), server-rendered by `@astrojs/react`:
  `Home`, `Table`, `Section` (the nested `<section>`, with the layout's slot passed as React `children`) and
  `EntryList`. The `<h1>` of `/nested` and `/stream` is plain markup in the `.astro` page.
- Server data: the frontmatter of `pages/table/[rows].astro` reads `Astro.params.rows`, answers a bad value with
  `return Astro.rewrite('/404')` (the docs' way to render the custom `404.astro` page: status `404`, inside the
  root layout), builds the rows and passes them to `<Table>` as props.
- Interactivity: Astro's default. A framework component without a `client:*` directive is rendered to HTML only,
  so the pages load no script at all and no data is serialized (0 bytes of client JavaScript in the parity check).
  This is the default the docs describe, not a setting: hydration would need `client:load` on each component.

## `/stream`: in-order streaming, no fallback

Astro streams on-demand pages in document order. The docs' way to stream a slow part ("Using streaming to improve
page performance") is to move the `await` into its own component: `stream.astro` renders `<h1>Stream</h1>`, then
`<Entries />`, an Astro component whose frontmatter awaits the 20 ms promise and then renders `<EntryList>`.
Everything above `<Entries />` is flushed first: the headers and the document up to the `<h1>`, then the list in a
second chunk after the 20 ms.

Deviation from the spec: there is no Suspense boundary and no `<p>Loading</p>` fallback, ever. Astro has no
out-of-order streaming, so it cannot send a fallback and replace it later in the same response:
- a React `<Suspense>` inside a React component does not help: `@astrojs/react` reads each component's React
  stream to the end before Astro writes it, so the fallback, the content and React's swap script would all arrive
  together, after the 20 ms;
- a server island (`server:defer` with a `slot="fallback"`) sends the fallback first, but the list is not in the
  response: a client script fetches it from a second endpoint. The page would need client JavaScript and a second
  request, and its text would not hold the list.
The parity check drops the word `Loading`, so the page reaches parity; time to first byte against time to last
byte stays comparable (first bytes before the wait, last byte after it).

## Deployment

The image follows Astro's multi-stage SSR Docker recipe (production dependencies in `node_modules`, `dist/`,
`CMD ["node", "./dist/server/entry.mjs"]`) on `node:24.23.0-alpine`, with `HOST=0.0.0.0` and `PORT=8080`.

## Notes for a fair comparison

- `NODE_ENV=production` is set in the image although the Astro recipe does not set it: the server bundle imports
  `react` and `react-dom/server` from `node_modules`, and without `NODE_ENV=production` they resolve to React's
  development builds. Next.js's image sets it too.
- The standalone server checks the filesystem before each on-demand page: its static handler `lstat`s the path
  under `dist/client` and asks `send` for the file, and only on a miss passes the request to the renderer. That
  cost is in every measure, `/health` included; it is how the adapter's documented standalone mode serves.
- Each React component is a separate `renderToReadableStream` call, read to a string, then joined by Astro's
  renderer: `/nested` makes three React renders, the other pages one.
- The Node adapter enables sessions with filesystem storage by default (the build logs it). No page uses
  `Astro.session`, so nothing is read or written; `session: false` is left out to keep the default.
- The standalone server does not compress responses (Next.js gzips by default); the parity check reports
  uncompressed and gzip sizes for both.
- `content-type` is `text/html` without a charset (the document declares `<meta charset="utf-8">`).
- The image is large: the recipe's production `node_modules` holds `astro` itself and its build tooling.
