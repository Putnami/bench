import { api, application, http, logger, type ServerOptions } from '@putnami/application';
import { sql } from '@putnami/database';
import { tasksMigrations } from './db/tasks';
import { builtProfile } from './profile';

// PROFILE picks the bench profile (README, "Profiles"). The profiles are the rungs of a ladder: each adds one
// layer of the framework to the rung below, through documented options only.
// - `bare`: http() with its per-request work off, no async request context, no request log.
// - `minimal`: plus the async request context.
// - `secure`: plus the secure defaults of http(): origin guard, security headers, method handling, request
//   deadline, body size limit. Content negotiation stays off.
// - `logged`: plus logger(), the structured request log.
// - `default`: plus content negotiation: http() and logger() as the starter ships them.
// - `observed` runs the `default` build with OTEL_EXPORTER_OTLP_ENDPOINT set (api/harness/lib.sh): application()
//   then adds the telemetry plugin by itself, as Putnami Cloud deploys a workload.
const profile = builtProfile ?? process.env['PROFILE'] ?? 'default';
const off: ServerOptions = {
  secure: false,
  httpMethods: false,
  requestTimeoutMs: 0,
  maxBodySizeBytes: 0,
  contentNegotiation: false,
};
const ladder: Record<string, { http: ServerOptions; logger: boolean }> = {
  bare: { http: { ...off, asyncContext: false }, logger: false },
  minimal: { http: off, logger: false },
  secure: { http: { contentNegotiation: false }, logger: false },
  logged: { http: { contentNegotiation: false }, logger: true },
  default: { http: {}, logger: true },
  observed: { http: {}, logger: true },
};
const rung = ladder[profile];
if (!rung) throw new Error(`PROFILE must be one of ${Object.keys(ladder).join(', ')}, not ${profile}`);

export const app = () => {
  const root = application().use(http(rung.http));
  return (rung.logger ? root.use(logger()) : root)
    .use(sql({ autoApply: true }))
    .use(tasksMigrations)
    .use(api());
};
