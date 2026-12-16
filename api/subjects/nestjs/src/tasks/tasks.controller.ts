import { Body, Controller, Delete, Get, HttpCode, Param, ParseUUIDPipe, Patch, Post, Query } from '@nestjs/common';
import { CheckTasksDto, CreateTaskDto, ListTasksQuery, UpdateTaskDto } from './task.dto.js';
import { TasksService } from './tasks.service.js';

@Controller('tasks')
export class TasksController {
  constructor(private readonly tasks: TasksService) {}

  @Post()
  create(@Body() body: CreateTaskDto) {
    return this.tasks.create(body.title, body.done ?? false);
  }

  @Post('check')
  @HttpCode(200)
  check(@Body() body: CheckTasksDto) {
    return this.tasks.check(body.items);
  }

  @Get()
  async list(@Query() query: ListTasksQuery) {
    return { items: await this.tasks.list(query.limit) };
  }

  @Get(':id')
  get(@Param('id', ParseUUIDPipe) id: string) {
    return this.tasks.get(id);
  }

  @Patch(':id')
  update(@Param('id', ParseUUIDPipe) id: string, @Body() body: UpdateTaskDto) {
    return this.tasks.update(id, body.title, body.done);
  }

  @Delete(':id')
  @HttpCode(204)
  remove(@Param('id', ParseUUIDPipe) id: string) {
    return this.tasks.remove(id);
  }
}
