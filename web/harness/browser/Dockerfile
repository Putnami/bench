# Chromium for part C and the hydration check: Playwright's image, with the same Playwright version
# (package.json, package-lock.json). The image by digest: a tag can be pushed again, with another Chromium build or
# Ubuntu packages (web/harness/README.md, "Pinned versions").
FROM mcr.microsoft.com/playwright:v1.65.2-noble@sha256:d25b33f3d4d72b7cdc149823ebe8ced8df5d9cd2ceb543cfc92e1bfac071d2e5
WORKDIR /w
COPY package.json package-lock.json /w/
RUN npm ci
COPY browser.cjs /w/
