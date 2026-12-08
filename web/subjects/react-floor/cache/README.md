# react-floor

Part B of the floor of the `web` bench ([web/SPEC.md](../../../SPEC.md)): the part A servers with an in-memory cache
written for this bench in `app.tsx`, because React, Bun and Node.js ship none. `server.tsx` serves it on Bun,
`server.node.tsx` on Node.js. It shows what a cache hit costs with no framework around it.

```bash
bun install && bun server.tsx
docker build --target bun -t web-react-floor-cache .        # the bench image on Bun (web/harness/build.sh)
docker build --target node -t web-react-floor-node-cache .  # the bench image on Node.js
```

| Route | Mode in the spec | What this subject does |
|---|---|---|
| `/`, `/static` | static, rendered at build | Rendered once at start-up, then served from memory |
| `/isr` | revalidated every 5 s | Stale-while-revalidate: the last render answers; after 5 s a request also starts one new render in the background |
| `/tagged` | revalidated on demand, tag `content` | Cached with no time limit under the tag `content`; `POST /publish` drops it. A render that started before a publish is answered but not stored |
| `/user/cached` | per user, 60 s | Cached for 60 s under the key of the `uid` cookie (or `guest`) |
| `/user/live` | none | Rendered for every request |

- **One render per key.** Requests for a key that is rendering wait for that render.
- **Counter.** A React island: `counter.client.tsx`, bundled into `counter.js`, hydrates each `[data-island=counter]`
  with `CounterButton` (`counter.tsx`). `/` is the document page and loads no script.
- **Headers.** No `Cache-Control`, no `ETag`: the subject answers `200` to every conditional request.
