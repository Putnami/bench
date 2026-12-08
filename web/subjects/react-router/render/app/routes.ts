import { type RouteConfig, index, route } from "@react-router/dev/routes";

export default [
  index("routes/home.tsx"),
  route("health", "routes/health.ts"),
  route("table/:rows", "routes/table.tsx"),
  route("nested", "routes/nested.tsx", [
    route("a", "routes/nested.a.tsx", [
      route("b", "routes/nested.a.b.tsx", [
        route("c", "routes/nested.a.b.c.tsx"),
      ]),
    ]),
  ]),
  route("stream", "routes/stream.tsx"),
  route("*", "routes/not-found.tsx"),
] satisfies RouteConfig;
