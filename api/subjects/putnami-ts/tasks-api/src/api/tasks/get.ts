import { BadRequestException, endpoint, Optional } from '@putnami/application';
import { TaskRepository } from '../../db/tasks';

const tasks = new TaskRepository();
const LIMIT_ERROR = 'query.limit must be an integer from 1 to 100';

export default endpoint()
  .query({ limit: Optional(String) })
  .handle(async (ctx) => {
    const { limit: raw } = ctx.queryParams();
    let limit = 20;
    if (raw !== undefined) {
      if (!/^\d+$/.test(raw)) throw new BadRequestException(LIMIT_ERROR);
      limit = Number(raw);
      if (limit < 1 || limit > 100) throw new BadRequestException(LIMIT_ERROR);
    }
    return { items: await tasks.list(limit) };
  });
