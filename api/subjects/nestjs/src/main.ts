import { NestFactory } from '@nestjs/core';
import type { NestExpressApplication } from '@nestjs/platform-express';
import { AppModule } from './app.module.js';
import { configure, createOptions, parseProfile } from './setup.js';

async function bootstrap() {
  const profile = parseProfile(process.env.PROFILE);
  const app = await NestFactory.create<NestExpressApplication>(AppModule, createOptions(profile));
  configure(app, profile);
  app.enableShutdownHooks();
  await app.listen(Number(process.env.PORT ?? 8080), '0.0.0.0');
}
await bootstrap();
