# Two stages, as the nestjs subject: the build compiles the TypeScript, the image keeps the production
# dependencies only and runs dist/. The service listens on 0.0.0.0, as Fastify's "Recommendations" asks in a container.
FROM node:26.15.0@sha256:dbb2466ce9312874d6fb2e7424c0b85a11ba3da17d1c322d0760c78c47d031ff AS build
WORKDIR /usr/src/app
COPY package.json package-lock.json ./
RUN npm ci
COPY tsconfig.json ./
COPY src ./src
RUN npm run build

FROM node:26.15.0-slim@sha256:d1bc497dd8ceb2b022365a924f667bca16d1cfe64079911ede70f426a8346818 AS runtime
WORKDIR /usr/src/app
ENV NODE_ENV=production PORT=8080
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY --from=build /usr/src/app/dist ./dist
USER node
EXPOSE 8080
CMD ["node", "dist/index.js"]
