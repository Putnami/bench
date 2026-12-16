import { Module } from '@nestjs/common';
import { poolProvider } from './database.js';
import { HealthController } from './health.controller.js';
import { TasksController } from './tasks/tasks.controller.js';
import { TasksService } from './tasks/tasks.service.js';

@Module({
  controllers: [HealthController, TasksController],
  providers: [poolProvider, TasksService],
})
export class AppModule {}
