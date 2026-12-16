import { api, application, http, logger } from '@putnami/application';
import { react } from '@putnami/web';

/**
 * The profiles of web/subjects/putnami-web/README.md, from `PROFILE`:
 * - `minimal` drops the work the floor pair leaves out (web/SPEC.md, "Pairs"): the `logger()` middleware and the
 *   protections, that is the security middleware (origin guard, security headers), the request deadline, the
 *   body size limit, the page security headers and the CSRF cookie, and the compression of page HTML. It keeps
 *   the automatic HEAD and OPTIONS answers: `secure: false` turns them off unless `httpMethods` is set, so it
 *   sets them.
 * - `bare` also drops the automatic HEAD and OPTIONS answers. A diagnostic, never compared.
 */
const profile = process.env['PROFILE'];
const bare = profile === 'bare';
const unprotected = bare || profile === 'minimal';

export const app = () => {
  const root = unprotected ? application() : application().use(logger());
  // Content negotiation stays on: react() routes a path to its HTML or its JSON by the Accept header.
  const noProtections = { secure: false, requestTimeoutMs: 0, maxBodySizeBytes: 0 };
  let httpOptions: Parameters<typeof http>[0] = {};
  if (bare) httpOptions = { ...noProtections, httpMethods: false };
  else if (unprotected) httpOptions = { ...noProtections, httpMethods: { head: true, options: true } };
  const pages = unprotected ? react({ securityHeaders: false, csrf: false, compression: false }) : react();
  return root.use(http(httpOptions)).use(api()).use(pages);
};
