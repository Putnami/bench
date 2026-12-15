# putnami-web

The `web` workload ([web/SPEC.md](../../SPEC.md)) on Putnami's web framework (`@putnami/web`), on Bun. An anchor.

| Item | Value |
|---|---|
| Framework | `@putnami/web`, `@putnami/application`, `@putnami/runtime` 0.7.0 |
| CLI | `putnami` 0.7.0, pinned by each workspace (`putnami pin`, in `putnami.lock.json`) |
| Runtime | Bun 1.4.5, pinned by each workspace (`putnami.lock.json`) |
| Parts | A ([render/](render/README.md)), B ([cache/](cache/README.md)), C (in the images of A and B) |
| Reviewer | none yet |

## Profiles

| Profile | What changes |
|---|---|
| `default` | The `typescript-web` template's plugins: `logger()`, `http()`, `api()`, `react()`. `logger()` runs a middleware on every request and writes its access line at `debug` only: at the default level, no line per request. Measured, never head to head |
| `minimal` | No `logger()`, `http({ secure: false, httpMethods: { head: true, options: true }, requestTimeoutMs: 0, maxBodySizeBytes: 0 })` (no security middleware, no request deadline, no body size limit), and `react({ securityHeaders: false, csrf: false, compression: false })`: no page security headers, no CSRF cookie, no compression of page HTML. It keeps the automatic `HEAD` and `OPTIONS` answers: `secure: false` turns them off unless `httpMethods` is set. [profiles/minimal.env](profiles/minimal.env) sets `PROFILE=minimal`. Same image. The compared profile: the floor-pair side ([web/SPEC.md](../../SPEC.md#pairs)) |
| `bare` | `minimal` with `httpMethods: false`: no automatic `HEAD` and `OPTIONS` answers. Content negotiation stays on, because `react()` routes by `Accept`. [profiles/bare.env](profiles/bare.env) sets `PROFILE=bare`. Same image. A diagnostic, never compared head to head |

## Pairs

- **Floor-pair side:** `minimal`.
- **Price of the defaults:** `default` − `minimal` prices the `logger()` middleware and the protections, `minimal` − `bare` the automatic `HEAD` and `OPTIONS` answers ([web/SPEC.md](../../SPEC.md#pairs)).
- **Work the other side may not do:** client JavaScript and CSS sent gzipped, also to a request without `Accept-Encoding`, and an `ETag` on the part B cached pages in `minimal` (see Headers).
- **Hydration payload:** as `react()` ships it; the part B counter is an island (`counter.island.tsx`). Kept as shipped; part C and the parity record report its bytes.
- **Page classes:** part B `/` is the document page, `.static()` with no client script. Part A pages hydrate the full page: 0.7.0 has no per-request page without hydration ([web/SPEC.md](../../SPEC.md#page-classes)).

## Images

Each part is a standalone Putnami workspace, created with `putnami init` from the `typescript-web` template, then moved to 0.7.0 with `putnami upgrade --version 0.7.0` and `putnami pin 0.7.0`. `web/harness/build.sh` runs, in each one, `putnami install` and `putnami package --projects web --docker-load --docker-tag bench --platform linux/<arch>`, then tags the image `web-putnami-web-render` or `web-putnami-web-cache`.

## Headers

- **ETag on the cached pages.** The part B pages `/`, `/static`, `/isr` and `/tagged` declare the `Cache-Control` that Next.js sends for the same page, and `etag: true`, as `rendering-modes.md` shows. The framework computes the `ETag` once per cached document, in every profile, and answers `304` to a matching `If-None-Match` ([web/SPEC.md](../../SPEC.md#pairs)). `/user/cached` and the part A pages send none.
- **Client scripts always gzip.** `@putnami/web` writes its client JavaScript and CSS gzipped at build and sends them with `Content-Encoding: gzip`, also to a request without `Accept-Encoding`. No option turns it off.
- **HTML compressed in `default`.** `react()` compresses page HTML for a request whose `Accept-Encoding` accepts it: Brotli first, then gzip, with `Vary: Accept-Encoding`. `minimal` and `bare` turn it off with `compression: false`. The load sends no `Accept-Encoding`, so a page under load is plain in every profile.
- **No `X-Powered-By`.**
