import path from "node:path";
import type { NextConfig } from "next";

// The minimal profile (web/SPEC.md, "Pairs") turns off what the other subjects do not do: the ETag, the
// X-Powered-By header and the compression. Read at build time: the standalone server keeps the config it was built with.
const minimal = process.env.PROFILE === "minimal";

const nextConfig: NextConfig = {
  output: "standalone",
  generateEtags: !minimal,
  poweredByHeader: !minimal,
  compress: !minimal,
  // Cache Components: 'use cache', cacheLife and cacheTag, and partial prerendering.
  cacheComponents: true,
  // Pin the root: a lockfile higher up the tree must not be picked as the root.
  outputFileTracingRoot: path.join(__dirname),
  turbopack: { root: path.join(__dirname) },
};

export default nextConfig;
