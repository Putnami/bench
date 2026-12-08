import type { Config } from "@react-router/dev/config";

export default {
  // Server-side render every request (the default); no prerender list, so nothing is generated at build time.
  ssr: true,
} satisfies Config;
