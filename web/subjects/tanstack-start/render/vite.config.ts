import { tanstackStart } from "@tanstack/react-start/plugin/vite";
import viteReact from "@vitejs/plugin-react";
import { nitro } from "nitro/vite";
import { defineConfig } from "vite";

// The documented Node.js deployment: the Nitro Vite plugin, node .output/server/index.mjs.
// No prerender, no route rules, no cache: every request renders.
export default defineConfig({
  plugins: [tanstackStart(), nitro(), viteReact()],
});
