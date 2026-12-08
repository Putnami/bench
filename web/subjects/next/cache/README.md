# next

Part B of the `next` subject ([web/SPEC.md](../../../SPEC.md)): Next.js 16 App Router with its classic caching, standalone
output. Static pages are prerendered (`force-static`), `/isr` sets `revalidate = 5`, `/tagged` caches its
data with `unstable_cache` under the tag `content` and `POST /publish` calls `revalidateTag("content", { expire: 0 })`.
The user pages read the `uid` cookie, which makes them dynamic: Next.js renders them for every request, and
`/user/cached` caches only the user's data (`unstable_cache`, keyed by the user, 60 s).

```bash
docker build -t web-next-cache .   # the bench image (web/harness/build.sh)
```
