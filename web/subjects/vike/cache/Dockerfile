# syntax=docker/dockerfile:1
FROM node:24.23.0-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:24.23.0-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

# Bun, for a campaign on Bun (METHOD.md, section 2): the same build and dependencies, `bun ./dist/server/index.mjs`.
# The server imports srvx, which resolves to its Bun adapter (Bun.serve) on Bun. The harness builds it with --target bun
# (subject vike-bun).
FROM oven/bun:1.4.5-alpine AS bun
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080
COPY --from=deps --chown=bun:bun /app/node_modules ./node_modules
COPY --from=build --chown=bun:bun /app/package.json ./
COPY --from=build --chown=bun:bun /app/dist ./dist
USER bun
EXPOSE 8080
CMD ["bun", "./dist/server/index.mjs"]

# https://vike.dev/self-host: `vike build`, then `node ./dist/server/index.mjs`. Without a target, the last stage.
FROM node:24.23.0-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080
COPY --from=deps --chown=node:node /app/node_modules ./node_modules
COPY --from=build --chown=node:node /app/package.json ./
COPY --from=build --chown=node:node /app/dist ./dist
USER node
EXPOSE 8080
CMD ["node", "./dist/server/index.mjs"]
