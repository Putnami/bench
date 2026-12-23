import { endpoint, NotFoundException, Uuid } from '@putnami/application';
import { TaskRepository } from '../../../db/tasks';

const tasks = new TaskRepository();

export default endpoint()
  .params({ id: Uuid })
  .handle(async (ctx) => {
    const task = await tasks.byId(ctx.params.id);
    if (!task) throw new NotFoundException('task not found');
    return task;
  });
