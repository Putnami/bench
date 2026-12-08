// @ts-check
import { defineConfig, memoryCache } from 'astro/config';
import node from '@astrojs/node';
import react from '@astrojs/react';

// Pages render on demand by default; `/` and `/static` opt in to prerendering.
// The route cache uses Astro's built-in in-memory provider, the docs' setup for the Node adapter.
export default defineConfig({
  output: 'server',
  adapter: node({ mode: 'standalone' }),
  integrations: [react()],
  cache: { provider: memoryCache() },
});
