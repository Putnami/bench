# web

Part B of the `putnami-web` subject (`web/SPEC.md` of the bench), made from part A's project in
`../../render/web/`. Static pages use `page().static()` with a `loader().static()`,
`/isr` `static({ revalidate: 5 })`, `/tagged` `static({ revalidate: { tags: ['content'] } })` and `POST /publish`
(`src/api/publish/post.ts`) calls `revalidateTag('content')`. The user pages sit under a layout whose middleware sets
`ctx.user` from the `uid` cookie; `/user/cached` is `page().cache({ ttl: 60_000 })`, whose default key carries the
user. Each page also declares the HTTP headers Next.js sends by default for the same page (`.cache({ sMaxAge, etag })`).

```bash
putnami build --projects web
putnami package --projects web --docker-load --docker-tag bench   # image web:bench; web/harness/build.sh tags it web-putnami-web-cache
docker run --rm -p 8080:8080 web:bench
```
