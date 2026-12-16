// The validation of api/SPEC.md, written by hand as the bun subject's src/validate.ts: Express ships no
// validation library. A title counts Unicode code points.
export const TITLE_MAX = 200;
export const LIMIT_DEFAULT = 20;
export const LIMIT_MAX = 100;

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export type Result<T> = { ok: true; value: T } | { ok: false; error: string };

const fail = (error: string): { ok: false; error: string } => ({ ok: false, error });

export function isUuid(s: string): boolean {
  return UUID_RE.test(s);
}

function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

function checkTitle(v: unknown): Result<string> {
  if (typeof v !== "string") return fail("title must be a string");
  const length = [...v].length;
  if (length < 1 || length > TITLE_MAX) return fail(`title must be 1 to ${TITLE_MAX} characters`);
  return { ok: true, value: v };
}

export function parseCreate(body: unknown): Result<{ title: string; done: boolean }> {
  if (!isObject(body)) return fail("body must be a JSON object");
  const title = checkTitle(body.title);
  if (!title.ok) return title;
  if (body.done !== undefined && typeof body.done !== "boolean") return fail("done must be a boolean");
  return { ok: true, value: { title: title.value, done: body.done ?? false } };
}

/** Names the field that makes one item of POST /tasks/check invalid, with the rules of POST /tasks. */
export function invalidField(item: unknown): "title" | "done" | undefined {
  if (!isObject(item)) return "title";
  if (!checkTitle(item.title).ok) return "title";
  if (item.done !== undefined && typeof item.done !== "boolean") return "done";
  return undefined;
}

export function parsePatch(body: unknown): Result<{ title?: string; done?: boolean }> {
  if (!isObject(body)) return fail("body must be a JSON object");
  if (body.title === undefined && body.done === undefined) return fail("body must set title or done");
  const out: { title?: string; done?: boolean } = {};
  if (body.title !== undefined) {
    const title = checkTitle(body.title);
    if (!title.ok) return title;
    out.title = title.value;
  }
  if (body.done !== undefined) {
    if (typeof body.done !== "boolean") return fail("done must be a boolean");
    out.done = body.done;
  }
  return { ok: true, value: out };
}

export function parseLimit(raw: string | null): Result<number> {
  if (raw === null) return { ok: true, value: LIMIT_DEFAULT };
  if (!/^\d+$/.test(raw)) return fail(`limit must be an integer from 1 to ${LIMIT_MAX}`);
  const n = Number(raw);
  if (n < 1 || n > LIMIT_MAX) return fail(`limit must be an integer from 1 to ${LIMIT_MAX}`);
  return { ok: true, value: n };
}
