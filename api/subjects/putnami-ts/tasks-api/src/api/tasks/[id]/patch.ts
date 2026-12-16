import { BadRequestException, endpoint, NotFoundException, Optional, Uuid } from '@putnami/application';
import { TaskRepository } from '../../../db/tasks';
import { TITLE_MAX, validTitle } from '../../../validation';

const tasks = new TaskRepository();

export default endpoint()
  .params({ id: Uuid })
  .body({ title: Optional(String), done: Optional(Boolean) })
  .handle(async (ctx) => {
    const { title, done } = await ctx.body();
    if (title === undefined && done === undefined) throw new BadRequestException('body must set title or done');
    if (title !== undefined && !validTitle(title)) {
      throw new BadRequestException(`body.title must be 1 to ${TITLE_MAX} characters`);
    }
    const task = await tasks.patch(ctx.params.id, { title, done });
    if (!task) throw new NotFoundException('task not found');
    return task;
  });
