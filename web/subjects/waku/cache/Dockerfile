# syntax=docker/dockerfile:1
FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# Bun, for a campaign on Bun (METHOD.md, section 2): Waku's Bun adapter, as its README shows under "Bun (experimental)".
# src/waku.server.tsx is waku.server.bun.tsx, the build runs `bun run --bun build` on the same dependencies, and Bun
# starts dist/serve-bun.js, the server the adapter writes. The harness builds it with --target bun (subject waku-bun).
FROM oven/bun:1.4.5-alpine@sha256:da816670775f4c2b4e990b6b1847cf5540dcdc721a42033dd331ce7a88ba6a3b AS bun-build
WORKDIR /app
COPY --from=build /app/node_modules ./node_modules
COPY . .
RUN cp waku.server.bun.tsx src/waku.server.tsx && bun run --bun build

FROM oven/bun:1.4.5-alpine@sha256:da816670775f4c2b4e990b6b1847cf5540dcdc721a42033dd331ce7a88ba6a3b AS bun
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080 \
    HOST=0.0.0.0
COPY --from=bun-build --chown=bun:bun /app/dist ./dist
USER bun
EXPOSE 8080
CMD ["bun", "dist/serve-bun.js"]

# Waku's documented standalone deployment: the build output in dist is the only folder to copy,
# then `node dist/serve-node.js` (what `waku start` runs). Without a target, the last stage.
FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS runtime
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080 \
    HOST=0.0.0.0
COPY --from=build --chown=node:node /app/dist ./dist
USER node
EXPOSE 8080
CMD ["node", "dist/serve-node.js"]
