import { tanstackStart } from "@tanstack/react-start/plugin/vite";
import viteReact from "@vitejs/plugin-react";
import { nitro } from "nitro/vite";
import { defineConfig } from "vite";

// The documented Node.js deployment: the Nitro Vite plugin, node .output/server/index.mjs.
// Static prerendering writes `/` and `/static` to HTML files at build. Only these two: no automatic
// discovery and no crawling, because the layout links to /user/cached, which depends on the request.
// Nitro does not serve these files yet: Start writes them after Nitro lists its public files
// (https://github.com/TanStack/router/issues/7473). No Nitro route rules: the TanStack Start docs do not use them.
export default defineConfig({
  plugins: [
    tanstackStart({
      prerender: { enabled: true, autoStaticPathsDiscovery: false, crawlLinks: false },
      pages: [{ path: "/" }, { path: "/static" }],
    }),
    nitro(),
    viteReact(),
  ],
});
