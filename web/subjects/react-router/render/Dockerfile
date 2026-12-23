# syntax=docker/dockerfile:1
# The official React Router template's Dockerfile (react-router-templates/default), with two changes:
# react-router-serve started directly instead of through `npm run start`, and a `minimal` target that starts
# server.js, the minimal profile's server (profiles/minimal.build). Without a target, the last stage: the default.
# The bun and minimal-bun targets start the same servers on Bun (subject react-router-bun).
FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS development-dependencies-env
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS production-dependencies-env
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS build-env
WORKDIR /app
COPY . .
COPY --from=development-dependencies-env /app/node_modules /app/node_modules
RUN npm run build

FROM node:24.24.0-alpine@sha256:0b019592717d952c939500c73f855a8441f7b6d0b9ad4b4cdcaf086c7de477c4 AS runtime
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080
COPY package.json package-lock.json ./
COPY --from=production-dependencies-env /app/node_modules /app/node_modules
COPY --from=build-env /app/build /app/build
EXPOSE 8080

FROM runtime AS minimal
COPY server.js ./
CMD ["node", "server.js"]

# Bun, for a campaign on Bun (METHOD.md, section 2): the same build and dependencies, each server started by Bun.
# The harness builds bun (subject react-router-bun) and minimal-bun (its minimal profile).
FROM oven/bun:1.4.5-alpine@sha256:da816670775f4c2b4e990b6b1847cf5540dcdc721a42033dd331ce7a88ba6a3b AS bun-runtime
WORKDIR /app
ENV NODE_ENV=production \
    PORT=8080
COPY package.json package-lock.json ./
COPY --from=production-dependencies-env /app/node_modules /app/node_modules
COPY --from=build-env /app/build /app/build
EXPOSE 8080

FROM bun-runtime AS minimal-bun
COPY server.js ./
CMD ["bun", "server.js"]

FROM bun-runtime AS bun
CMD ["bun", "./node_modules/.bin/react-router-serve", "./build/server/index.js"]

FROM runtime
# The template's `npm run start` runs exactly this command; started directly, the container is one Node.js process.
CMD ["./node_modules/.bin/react-router-serve", "./build/server/index.js"]
