import { BadRequestException, endpoint, json } from '@putnami/application';
import { TaskRepository } from '../../db/tasks';
import { TaskInput, TITLE_MAX, validTitle } from '../../validation';

const tasks = new TaskRepository();

export default endpoint()
  .body(TaskInput)
  .handle(async (ctx) => {
    const { title, done } = await ctx.body();
    if (!validTitle(title)) throw new BadRequestException(`body.title must be 1 to ${TITLE_MAX} characters`);
    return json(await tasks.create(title, done ?? false), { status: 201 });
  });
