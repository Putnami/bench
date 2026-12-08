// @ts-check
import { defineConfig } from 'astro/config';
import node from '@astrojs/node';
import react from '@astrojs/react';

// Every page is rendered on demand (no prerendering), by the Node.js adapter's standalone server.
// No cache provider is configured, so Astro's route cache is off.
export default defineConfig({
  output: 'server',
  adapter: node({ mode: 'standalone' }),
  integrations: [react()],
});
