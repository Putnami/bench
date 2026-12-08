import type { APIRoute } from 'astro';
import { publish } from '../lib/content';

// Publishes a new content version and purges the route cache entries tagged `content`.
export const POST: APIRoute = async (context) => {
  const version = publish();
  await context.cache.invalidate({ tags: ['content'] });
  return Response.json({ version });
};
