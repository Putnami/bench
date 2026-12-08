import { type RouteConfig, index, route } from "@react-router/dev/routes";

export default [
  index("routes/home.tsx"),
  route("health", "routes/health.ts"),
  route("static", "routes/static.tsx"),
  route("isr", "routes/isr.tsx"),
  route("tagged", "routes/tagged.tsx"),
  route("user/cached", "routes/user.cached.tsx"),
  route("user/live", "routes/user.live.tsx"),
  route("publish", "routes/publish.ts"),
  route("*", "routes/not-found.tsx"),
] satisfies RouteConfig;
