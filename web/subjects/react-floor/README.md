# react-floor

React's own server rendering, routes matched by hand: the floor of the `web` workload ([web/SPEC.md](../../SPEC.md)), on each runtime the subjects use. Two subjects on the same pages (`app.tsx` in each part):

- **`react-floor`**, on Bun: `renderToReadableStream` behind `Bun.serve`. An anchor, and the floor of putnami-web.
- **`react-floor-node`**, on Node.js: `renderToPipeableStream`, React's server API for Node.js streams, behind `node:http`. The floor of the subjects on Node.js.

Neither is a framework to compare against. The two together price the runtime alone ([web/SPEC.md](../../SPEC.md#pairs)).

| Item | Value |
|---|---|
| Framework | none; `react`, `react-dom` 19.3.1 |
| Runtime | Subject `react-floor`: Bun 1.4.5 (`oven/bun:1.4.5-alpine`). Subject `react-floor-node`: Node.js 24.23.0 (`node:24.23.0-alpine`), its server compiled to one ES module by `bun build`, React left as a package |
| Parts | A ([render/](render/README.md)), B ([cache/](cache/README.md)), C (in the images of A and B) |
| Reviewer | none yet |

Both parts hydrate with React on the client: the floor of a hydrated React page, on the server and in the browser. Part A ships a client bundle that hydrates the full page. Part B adds an in-memory cache written for this bench, since React has none, and hydrates the counter as a React island.

## Profiles

| Profile | What changes |
|---|---|
| `default` | `Bun.serve` or `node:http`, no option added |

## Pairs

- **Floor-pair side:** `default`: no ETag, no compression, no `X-Powered-By`, no request log ([web/SPEC.md](../../SPEC.md#pairs)).
- **Work the other side may not do:** none.
- **Hydration payload:** in part A, `client.js` (`client.tsx` bundled by `bun build`), which reads the table rows back from the page's JSON data and hydrates the document; in part B, `counter.js` (`counter.client.tsx`), which hydrates each `[data-island=counter]`. Part C and the parity record report their bytes.

## Images

`web/harness/build.sh` builds `web-react-floor-render` and `web-react-floor-cache` with `--target bun`, and `web-react-floor-node-render` and `web-react-floor-node-cache` with `--target node`, on the bench machine, for its CPU architecture.
