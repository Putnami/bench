# web

Part A of the `putnami-web` subject (`web/SPEC.md` of the bench), made from Putnami's `typescript-web` template,
with `@putnami/ui` removed.

```bash
putnami build --projects web
putnami package --projects web --docker-load --docker-tag bench   # image web:bench; web/harness/build.sh tags it web-putnami-web-render
docker run --rm -p 8080:8080 web:bench
```
