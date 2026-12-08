import type { Config } from "@react-router/dev/config";

export default {
  // Server-side render every request (the default), except `/`: it is pre-rendered at build to
  // build/client/index.html, which react-router-serve sends as a file. `/static` is not in the list:
  // pre-rendered, it becomes build/client/static/index.html, and react-router-serve (express.static)
  // answers `/static` with a 301 to `/static/`.
  ssr: true,
  prerender: ["/"],
} satisfies Config;
