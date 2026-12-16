import { BadRequestException, endpoint } from '@putnami/application';
import { invalidField } from '../../../validation';

const SHAPE_ERROR = 'body must be {"items":[...]}';

// Validates each item with the rules of POST /tasks and reports the items it rejects.
// The body holds items of any shape, so the route reads it as JSON and validates each item.
export default endpoint().handle(async (ctx) => {
  let body: unknown;
  try {
    body = await ctx.req.json();
  } catch {
    throw new BadRequestException(SHAPE_ERROR);
  }
  const items = (body as { items?: unknown } | null)?.items;
  if (typeof body !== 'object' || body === null || !Array.isArray(items)) throw new BadRequestException(SHAPE_ERROR);
  const rejected: { index: number; field: 'title' | 'done' }[] = [];
  for (let index = 0; index < items.length; index++) {
    const field = invalidField(items[index]);
    if (field) rejected.push({ index, field });
  }
  return { accepted: items.length - rejected.length, rejected };
});
