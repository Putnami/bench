import type { Config } from "vike/types";

// https://vike.dev/pre-rendering#partial: this page is rendered to HTML at build; the server renders the others.
export default {
  prerender: true,
} satisfies Config;
