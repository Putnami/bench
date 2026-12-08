# syntax=docker/dockerfile:1
FROM node:24.23.0-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

FROM deps AS build
COPY . .
RUN npm run build

# Bun, for a campaign on Bun (METHOD.md, section 2): the hosting guide's Bun deployment, Nitro's bun preset, here set
# by NITRO_PRESET, the variable Nitro reads its preset from, then `bun run .output/server/index.mjs`. The harness
# builds it with --target bun (subject tanstack-start-bun).
FROM deps AS bun-build
ENV NITRO_PRESET=bun
COPY . .
RUN npm run build

FROM oven/bun:1.4.5-alpine AS bun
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
FROM node:24.23.0-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080 \
    HOST=0.0.0.0
COPY --from=build --chown=node:node /app/.output ./.output
USER node
EXPOSE 8080
CMD ["node", ".output/server/index.mjs"]
