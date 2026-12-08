# Chromium for part C and the hydration check: Playwright's image, with the same Playwright version.
FROM mcr.microsoft.com/playwright:v1.65.2-noble
WORKDIR /w
COPY package.json package-lock.json /w/
RUN npm ci
COPY browser.cjs /w/
