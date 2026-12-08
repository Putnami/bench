import { cache } from '../../lib/cache';
import { publish } from '../../lib/content';

// Publishes a new content version, then drops every cache entry whose key starts with `content`
// (waku-cache's invalidation by key prefix), so the next GET /tagged renders the new version.
export const POST = async (): Promise<Response> => {
  const version = publish();
  await cache.invalidate({ key: ['content'] });
  return Response.json({ version });
};
