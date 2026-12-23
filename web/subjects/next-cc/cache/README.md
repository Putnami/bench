# next-cc

Part B of the `next-cc` subject ([web/SPEC.md](../../../SPEC.md)): Next.js 16 with Cache Components
(`cacheComponents: true`): `'use cache'`, `cacheLife` and `cacheTag`, with partial prerendering. Static pages are
cached components prerendered at build; `/isr` is a component revalidated every 5 s and kept 10 minutes
(`cacheLife({ stale: 60, revalidate: 5, expire: 600 })`), so the whole page is prerendered at build and regenerated in
the background; its variants ([web/SPEC.md](../../../SPEC.md#variants-of-a-page)) are `/isr/short`, a short-lived cache
(`cacheLife({ stale: 5, revalidate: 5, expire: 60 })`) that is not prerendered, and `/isr/page`, `'use cache'` on the
page itself with the cache life of `/isr`; `/tagged` is cached under the tag `content` and `POST /publish` calls
`revalidateTag("content", { expire: 0 })`. On the user pages the shell is prerendered and the cookie is read at request
time; on `/user/cached` the user's part of the page is a component cached for 60 s and keyed by its argument, the
user: the closest Next.js comes to a per-user page cache. Standalone output.

```bash
docker build -t web-next-cc-cache .   # the bench image (web/harness/build.sh)
```
