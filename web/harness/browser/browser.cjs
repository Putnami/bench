// Part C of web/SPEC.md, and the hydration check of the cache-behavior scenario, in Chromium.
//
// usage: node browser.cjs measure <base-url> <out.json> <loads> <path>[@uid][,<path>[@uid]...]
//   A path with @uid loads with the cookie uid=<uid>. Each load: a new browser context (empty cache), CPU
//   slowed 4 times (CDP), no network throttling, the page loaded until the network is idle, then 1 s
//   more. Records lcp (the last largest-contentful-paint entry), tbt (the sum of each long task's time
//   over 50 ms, from the first contentful paint), the document's bytes and the bytes of the scripts the page loads (raw, and gzip
//   at level 6 computed here), and hydrated: a click on #counter turns "Clicked 0" into "Clicked 1"
//   within 5 s (null on a page without a counter). One unmeasured load first warms the server.
// usage: node browser.cjs hydrate <base-url> <out.json>
//   For each part B page, one context and two visits (the first fills the server's cache, the second is
//   served from it): hydrated, the Content Security Policy violations, the console errors, and the
//   fetch and XHR requests after load (a page that cannot read its inline data fetches it).
// Every context sends the harness's browser User-Agent: headless Chromium's own one counts as a bot.
const { chromium } = require('playwright');
const fs = require('node:fs');
const zlib = require('node:zlib');

const UA = process.env.UA;
const [mode, base, out, ...rest] = process.argv.slice(2);
const median = (v) => {
  const s = v.filter((x) => x !== null && x !== undefined).sort((a, b) => a - b);
  return s.length ? s[Math.floor((s.length - 1) / 2)] : null;
};
const gzip = (b) => zlib.gzipSync(b, { level: 6 }).length;

async function clickCounter(page, timeout) {
  if (!(await page.$('#counter'))) return null;
  try {
    await page.click('#counter', { timeout });
    await page.waitForFunction(() => document.querySelector('#counter')?.textContent?.includes('Clicked 1'), null, {
      timeout,
    });
    return true;
  } catch {
    return false;
  }
}

async function load(browser, url, uid) {
  const context = await browser.newContext({ userAgent: UA });
  if (uid) await context.addCookies([{ name: 'uid', value: uid, url }]);
  const page = await context.newPage();
  const cdp = await context.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await page.addInitScript(() => {
    window.__lcp = null;
    window.__long = [];
    new PerformanceObserver((l) => {
      for (const e of l.getEntries()) window.__lcp = e.startTime;
    }).observe({ type: 'largest-contentful-paint', buffered: true });
    new PerformanceObserver((l) => {
      for (const e of l.getEntries()) window.__long.push([e.startTime, e.duration]);
    }).observe({ type: 'longtask', buffered: true });
  });
  const bodies = [];
  page.on('response', (r) => {
    const type = r.request().resourceType();
    if (type === 'document' || type === 'script') bodies.push(r.body().then((b) => [type, b, r.url()], () => [type, null, r.url()]));
  });
  const res = await page.goto(url, { waitUntil: 'load', timeout: 60000 });
  await page.waitForLoadState('networkidle', { timeout: 30000 }).catch(() => {});
  await page.waitForTimeout(1000);
  const m = await page.evaluate(() => {
    const fcp = performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? null;
    const tbt = window.__long
      .filter(([start]) => fcp === null || start >= fcp)
      .reduce((sum, [, duration]) => sum + Math.max(0, duration - 50), 0);
    return { fcp, lcp: window.__lcp, tbt };
  });
  const hydrated = await clickCounter(page, 5000);
  const files = await Promise.all(bodies);
  const doc = files.find(([type]) => type === 'document');
  const js = files.filter(([type, b]) => type === 'script' && b);
  await context.close();
  return {
    status: res.status(),
    fcp_ms: m.fcp,
    lcp_ms: m.lcp,
    tbt_ms: m.tbt,
    html_bytes: doc?.[1]?.length ?? null,
    html_gzip_bytes: doc?.[1] ? gzip(doc[1]) : null,
    client_js_bytes: js.reduce((s, [, b]) => s + b.length, 0),
    client_js_gzip_bytes: js.reduce((s, [, b]) => s + gzip(b), 0),
    scripts: js.map(([, , u]) => new URL(u).pathname),
    hydrated,
  };
}

async function measure(browser) {
  const [loads, paths] = [Number(rest[0]), rest[1].split(',')];
  const result = {};
  for (const token of paths) {
    const [path, uid] = token.split('@');
    const url = new URL(path, base).href;
    await load(browser, url, uid);
    const runs = [];
    for (let i = 0; i < loads; i++) runs.push(await load(browser, url, uid));
    const pick = (k) => median(runs.map((r) => r[k]));
    const statuses = [...new Set(runs.map((r) => r.status))];
    const hyd = runs.map((r) => r.hydrated);
    result[path] = {
      loads,
      statuses,
      lcp_ms: pick('lcp_ms'),
      tbt_ms: pick('tbt_ms'),
      fcp_ms: pick('fcp_ms'),
      html_bytes: pick('html_bytes'),
      html_gzip_bytes: pick('html_gzip_bytes'),
      client_js_bytes: pick('client_js_bytes'),
      client_js_gzip_bytes: pick('client_js_gzip_bytes'),
      hydrated: hyd.every((h) => h === null) ? null : hyd.every((h) => h === true),
      valid: statuses.length === 1 && statuses[0] === 200,
      runs,
    };
  }
  return result;
}

async function visit(context, url) {
  const page = await context.newPage();
  const errors = [];
  const dataRequests = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text().slice(0, 300)));
  page.on('pageerror', (e) => errors.push(String(e).slice(0, 300)));
  page.on('request', (r) => {
    if (['fetch', 'xhr'].includes(r.resourceType())) dataRequests.push(new URL(r.url()).pathname);
  });
  await page.addInitScript(() => {
    window.__csp = [];
    document.addEventListener('securitypolicyviolation', (e) =>
      window.__csp.push(`${e.violatedDirective} ${e.blockedURI || 'inline'}`),
    );
  });
  const res = await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
  const hydrated = await clickCounter(page, 3000);
  const csp = await page.evaluate(() => window.__csp);
  const h1 = await page.evaluate(() => document.querySelector('h1')?.textContent ?? null);
  await page.close();
  return { status: res.status(), hydrated, h1, data_requests: dataRequests, csp_violations: csp, console_errors: errors };
}

async function hydrate(browser) {
  const pages = { static: '/static', isr: '/isr', tagged: '/tagged', 'user-cached': '/user/cached', 'user-live': '/user/live' };
  const result = {};
  for (const [name, path] of Object.entries(pages)) {
    const context = await browser.newContext({ userAgent: UA });
    const url = new URL(path, base).href;
    if (name.startsWith('user')) await context.addCookies([{ name: 'uid', value: '4242', url }]);
    result[name] = { miss: await visit(context, url), hit: await visit(context, url) };
    await context.close();
  }
  return result;
}

(async () => {
  const browser = await chromium.launch();
  const result = { browser: browser.version(), ...(mode === 'measure' ? await measure(browser) : await hydrate(browser)) };
  await browser.close();
  fs.writeFileSync(out, JSON.stringify(result, null, 1));
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
