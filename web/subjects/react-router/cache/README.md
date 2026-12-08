# react-router (cache)

Part B of the `react-router` subject ([web/SPEC.md](../../../SPEC.md)): the same React Router 8.5.3 framework mode,
versions, Dockerfile and `react-router-serve` server as part A (`../render/`). React Router keeps no page or data cache
on the server. Its documentation offers two things instead: pre-rendering at build, and the route `headers` export to
send `Cache-Control` to an HTTP cache. `/` is pre-rendered. Every other page runs its loader and renders for every
request, with the cache header its mode asks for. The bench runs no HTTP cache, so the headers are only recorded.

| Route | Mode in the spec | What this subject does | API used |
|---|---|---|---|
| `GET /health` | none | A resource route answers `ok` as `text/plain`. | resource route `loader` |
| `GET /` | static | Pre-rendered at build to `build/client/index.html`; `react-router-serve` sends the file. | `prerender` in `react-router.config.ts` |
| `GET /static` | static, rendered at build | Renders for every request (`fetchRows(1000)` each time); sends `Cache-Control: max-age=3600, s-maxage=86400`. | route `loader`, route `headers` export |
| `GET /isr` | revalidated every 5 s | Renders for every request; sends `Cache-Control: s-maxage=5`. | route `loader`, route `headers` export |
| `GET /tagged` | revalidated on demand, tag `content` | Renders for every request, no cache header. | route `loader` |
| `GET /user/cached` | per user, 60 s | Renders for every request from the `uid` cookie; sends `Cache-Control: private, max-age=60`. | route `loader`, route `headers` export |
| `GET /user/live` | none | The same page, rendered for every request, no cache header. | route `loader` |
| `POST /publish` | on-demand revalidation | Increments the content version and answers `{"version": n}`. There is no server cache to revalidate. | resource route `action`, `Response.json` |
| any other path | 404 | A `*` route throws a 404; the root `ErrorBoundary` renders `<h1>Not found</h1>` in the layout. | splat route, `data()`, `ErrorBoundary` |

The counter is a plain component with `useState`: React Router hydrates the whole page, as in part A.

## Deviations from the spec

- **No server cache.** React Router has no page, data or fetch cache and no revalidation API. Its documented way to
  cache a server-rendered page is HTTP caching with the route `headers` export
  (https://reactrouter.com/how-to/headers, https://reactrouter.com/start/framework/route-module). So every page but `/`
  waits the 20 ms of `fetchRows` and renders for every request: a "hit" costs the same as a miss.
- **`/static` is not pre-rendered.** React Router can pre-render it (`prerender` with `ssr: true`,
  https://reactrouter.com/how-to/pre-rendering), but it writes `build/client/static/index.html`, and `react-router-serve`
  serves `build/client` with `express.static`, whose default `redirect: true` answers `/static` with a `301` to
  `/static/`. A maintainer confirms it and points to a custom server
  (https://github.com/remix-run/react-router/issues/13906); `express.static` has no option to send `static/index.html`
  for `/static` without the redirect. So `/static` renders for every request and sends the `Cache-Control` of the
  docs' example (`max-age=3600, s-maxage=86400`, https://reactrouter.com/how-to/headers). `/` has no such problem:
  `express.static` sends `index.html` for `/` with `Cache-Control: public, max-age=0`, an `ETag` and a
  `Last-Modified`. The `minimal` profile sends no `ETag` ([../README.md](../README.md#profiles)).
- **`/isr` is fresh at every request.** The 5 s is only the `s-maxage=5` the page sends, in the form the docs show
  (`max-age=…, s-maxage=…`) for a shared cache. `generated-at` changes at every request.
- **No tag and no on-demand revalidation.** React Router has no cache tags and no purge. `/tagged` renders for every
  request, so it shows the new version at the first request after `POST /publish`. It sends no cache header: an HTTP
  cache in front would need a purge API outside the framework.
- **`/user/cached` is cached only by the user's browser.** The 60 s is `Cache-Control: private, max-age=60`. The docs
  show `max-age` in the `headers` export; `private` keeps a shared cache from storing one user's page. On the server,
  the page is the same work as `/user/live`.

## Build and run

```bash
npm ci && npm run build && PORT=8080 npm run start     # on the host
docker build -t web-react-router-cache .                               # the bench image (web/harness/build.sh)
```
