import { endpoint, NotFoundException, Uuid } from '@putnami/application';
import { TaskRepository } from '../../../db/tasks';

const tasks = new TaskRepository();

export default endpoint()
  .params({ id: Uuid })
  .handle(async (ctx) => {
    if (!(await tasks.remove(ctx.params.id))) throw new NotFoundException('task not found');
  });
