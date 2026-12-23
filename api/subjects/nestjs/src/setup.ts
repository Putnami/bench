import { ValidationPipe } from '@nestjs/common';
import type { NestApplicationOptions } from '@nestjs/common';
import type { NestExpressApplication } from '@nestjs/platform-express';

export const PROFILES = ['default', 'minimal'] as const;
export type Profile = (typeof PROFILES)[number];

/** Reads PROFILE, the bench profile (README, "Profiles"); every profile runs the same image. */
export function parseProfile(value: string | undefined): Profile {
  const profile = value ?? 'default';
  if (!(PROFILES as readonly string[]).includes(profile)) {
    throw new Error(`PROFILE must be ${PROFILES.join(', ')}, not ${profile}`);
  }
  return profile as Profile;
}

/** The options of NestFactory.create: `minimal` registers its JSON parser only. */
export function createOptions(profile: Profile): NestApplicationOptions {
  return { bodyParser: profile === 'default' };
}

/**
 * Configures the application of a profile: `default` as Nest documents it; `minimal` turns off what Express
 * does on each request by default, through documented options.
 */
export function configure(app: NestExpressApplication, profile: Profile): void {
  if (profile === 'minimal') {
    app.set('etag', false);
    app.disable('x-powered-by');
    app.useBodyParser('json');
  }
  app.useGlobalPipes(new ValidationPipe({ transform: true }));
}
