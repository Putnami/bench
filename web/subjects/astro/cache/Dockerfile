# syntax=docker/dockerfile:1
# Astro's multi-stage SSR recipe (docs: recipes/docker), on node:24.24.0-alpine.
FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS base
WORKDIR /app
COPY package.json package-lock.json ./

FROM base AS prod-deps
RUN npm ci --omit=dev

FROM base AS build-deps
RUN npm ci

FROM build-deps AS build
ENV ASTRO_TELEMETRY_DISABLED=1
COPY . .
RUN npm run build

# Bun, for a campaign on Bun (METHOD.md, section 2). Astro documents no production server on Bun: the same Node adapter
# output, ./dist/server/entry.mjs, started by Bun. The harness builds it with --target bun (subject astro-bun).
FROM oven/bun:1.4.5-alpine@sha256:da816670775f4c2b4e990b6b1847cf5540dcdc721a42033dd331ce7a88ba6a3b AS bun
WORKDIR /app
COPY package.json package-lock.json ./
COPY --from=prod-deps /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
ENV NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=8080
EXPOSE 8080
CMD ["bun", "./dist/server/entry.mjs"]

# Without a target, the last stage: Node.js.
FROM base AS runtime
COPY --from=prod-deps /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
# The recipe sets HOST and PORT only. NODE_ENV=production is added: the server bundle loads react and
# react-dom from node_modules, and without it they resolve to their development builds.
ENV NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=8080
EXPOSE 8080
CMD ["node", "./dist/server/entry.mjs"]
