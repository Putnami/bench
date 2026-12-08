# syntax=docker/dockerfile:1
# Two runtimes for the same pages (app.tsx), each with its own HTTP server and React's server API for it.
# The harness picks one with --target: bun (subject react-floor) or node (subject react-floor-node).
FROM oven/bun:1.4.5-alpine AS deps
WORKDIR /app
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile --production

# The client bundle, for the browser: React's production build, minified.
FROM deps AS client
COPY counter.tsx counter.client.tsx tsconfig.json ./
RUN bun build counter.client.tsx --target=browser --production --outfile=counter.js

# Node.js runs JavaScript: Bun compiles server.node.tsx and app.tsx to one ES module, React left as a package.
FROM deps AS node-build
COPY app.tsx server.node.tsx content.ts counter.tsx tsconfig.json ./
ENV NODE_ENV=production
RUN bun build server.node.tsx --target=node --format=esm --packages=external --outfile=server.node.mjs

FROM node:24.23.0-alpine AS node
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY --from=node-build /app/server.node.mjs ./
COPY --from=client /app/counter.js ./
ENV NODE_ENV=production PORT=8080
USER node
EXPOSE 8080
CMD ["node", "server.node.mjs"]

FROM deps AS bun
COPY app.tsx server.tsx content.ts counter.tsx tsconfig.json ./
COPY --from=client /app/counter.js ./
ENV NODE_ENV=production PORT=8080
USER bun
EXPOSE 8080
CMD ["bun", "server.tsx"]
