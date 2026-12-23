# syntax=docker/dockerfile:1
FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

FROM deps AS build
COPY . .
RUN npm run build

# Bun, for a campaign on Bun (METHOD.md, section 2): the hosting guide's Bun deployment, Nitro's bun preset, here set
# by NITRO_PRESET, the variable Nitro reads its preset from, then `bun run .output/server/index.mjs`. The harness
# builds it with --target bun (subject tanstack-start-bun). From Nitro 3.0.261211-rc, the preview server of the bun
# preset runs `bun run`, and the prerender of the cache part fetches its pages through that preview: the build stage
# needs the bun binary, the one of the runtime image.
FROM deps AS bun-build
COPY --from=oven/bun:1.4.5-alpine@sha256:da816670775f4c2b4e990b6b1847cf5540dcdc721a42033dd331ce7a88ba6a3b /usr/local/bin/bun /usr/local/bin/bun
ENV NITRO_PRESET=bun
COPY . .
RUN npm run build

FROM oven/bun:1.4.5-alpine@sha256:da816670775f4c2b4e990b6b1847cf5540dcdc721a42033dd331ce7a88ba6a3b AS bun
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080 \
    HOST=0.0.0.0
COPY --from=bun-build --chown=bun:bun /app/.output ./.output
USER bun
EXPOSE 8080
CMD ["bun", "run", ".output/server/index.mjs"]

# Nitro's node-server output is self-contained: .output holds the server bundle and the client assets. Without a
# target, the last stage.
FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS runtime
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080 \
    HOST=0.0.0.0
COPY --from=build --chown=node:node /app/.output ./.output
USER node
EXPOSE 8080
CMD ["node", ".output/server/index.mjs"]
