# waku

Part A of the `waku` subject ([web/SPEC.md](../../../SPEC.md)): Waku, the minimal React Server Components framework,
with its file-based pages router under `src/pages`, every layout and page rendered dynamically, on Node.js.

```bash
npm ci && npm run build && npm run start          # on the host (waku build, waku start)
docker build -t web-waku-render .                              # the bench image (web/harness/build.sh)
```

## Versions

| Package | Version |
|---|---|
| `waku` | 1.0.0-rc.5 (npm `latest` dist-tag on 2026-11-28; there is no stable 1.0 yet, and `create-waku` scaffolds this one) |
| `react`, `react-dom`, `react-server-dom-webpack` | 19.3.1 (the installed copies, bundled by the build) |
| `vite` / `@vitejs/plugin-rsc` / `@vitejs/plugin-react` | 8.4.0 / 0.5.39 / 6.3.0 (Waku's own dependencies) |
| `hono` / `@hono/node-server` | 4.13.23 / 2.1.11 (Waku's server) |
| Node.js | 24.23.0 (`node:24.23.0-alpine`) |

## How it renders

- `src/pages/_root.tsx` is the root element: Waku's default root (`charset`, `viewport`, its `ErrorBoundary`) plus `lang="en"`, which the default root lacks.
- `src/pages/_layout.tsx` is the root layout: the shared header, `<main>`, footer, and `<title>SSR bench</title>`, which React 19 hoists to the head (Waku's documented metadata API).
- `nested/_layout.tsx`, `nested/a/_layout.tsx`, `nested/a/b/_layout.tsx` are the three nested layouts; `nested/a/b/c/index.tsx` the page.
- `table/[rows].tsx` is an async server component: it reads the `rows` segment prop and builds the rows in `loadRows`. Out of range, it calls `requestNotFound()` from `waku/router/server` and returns `null`, so Waku answers `404` with `src/pages/404.tsx` (`unstable_notFound()` is deprecated in this release).
- `stream/index.tsx` renders `<h1>` and a `<Suspense fallback={<p>Loading</p>}>` around an async server component that waits 20 ms.
- `src/pages/_api/health.ts` is an API route: `GET /health` answers `ok` with no layout.
- Every root, layout and page exports `getConfig` returning `{ render: 'dynamic' }`: nothing is prerendered, `dist/public` holds only the client assets. Each request runs the React Server Components render, then the HTML render from that payload (`react-dom/server.edge`), and inlines the RSC payload for hydration.

## Deployment

Waku's documented Node.js deployment: `waku build`, then copy `dist` (the only folder needed, the server bundle includes React) and run `node dist/serve-node.js`, which is what `waku start` imports. The image does that on `node:24.23.0-alpine` with `NODE_ENV=production`, `PORT=8080`, `HOST=0.0.0.0`.

## Notes and deviations

- Starter choices left out: Tailwind, the React Compiler Babel preset, and the starter's `no-trailing-slash` middleware. The spec forbids a CSS framework, and the others are not Waku defaults (no `waku.config.ts`: Waku's built-in Vite setup).
- The build records each route's structure (which layout and page slots it has, no rendered content) in `dist/server/__waku_build_metadata.js`. That is how Waku's router works and has no switch. Layouts and pages still render on every request: a temporary timestamp in the home page and a log in the root layout changed on every request, checked before the image was built.
- The client JavaScript is a module script loaded by `import()` from an inline script and `<link rel="modulepreload">`, not a `<script src>`: `/assets/index-*.js` and `/assets/entry.server-*.js` on every page. The parity check and Chromium count both.
