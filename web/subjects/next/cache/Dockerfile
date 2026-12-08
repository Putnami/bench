# syntax=docker/dockerfile:1
FROM node:24.23.0-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

FROM deps AS build
ENV NEXT_TELEMETRY_DISABLED=1
# default, or minimal: next.config.ts reads it (profiles/minimal.build).
ARG PROFILE=default
COPY . .
RUN npm run build

# Bun, for a campaign on Bun (METHOD.md, section 2): the same standalone output, its server.js started by Bun.
# The harness builds it with --target bun (subject <name>-bun).
FROM oven/bun:1.4.5-alpine AS bun
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=8080 \
    HOSTNAME=0.0.0.0
COPY --from=build --chown=bun:bun /app/.next/standalone ./
COPY --from=build --chown=bun:bun /app/.next/static ./.next/static
USER bun
EXPOSE 8080
CMD ["bun", "server.js"]

# Node.js, the runtime the Next.js docs deploy on. Without a target, the last stage.
FROM node:24.23.0-alpine AS node
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=8080 \
    HOSTNAME=0.0.0.0
COPY --from=build --chown=node:node /app/.next/standalone ./
COPY --from=build --chown=node:node /app/.next/static ./.next/static
USER node
EXPOSE 8080
CMD ["node", "server.js"]
