import { Optional } from '@putnami/application';
import { validateSchema } from '@putnami/runtime';

export const TITLE_MAX = 200;

/** The body of POST /tasks, and of each item of POST /tasks/check. */
export const TaskInput = { title: String, done: Optional(Boolean) };

/** A title holds 1 to 200 characters, counted as Unicode code points. */
export function validTitle(title: string): boolean {
  const length = [...title].length;
  return length >= 1 && length <= TITLE_MAX;
}

/** The field an item breaks, or undefined when POST /tasks would accept it. */
export function invalidField(item: unknown): 'title' | 'done' | undefined {
  if (typeof item !== 'object' || item === null || Array.isArray(item)) return 'title';
  const { errors, data } = validateSchema(TaskInput, item);
  if (errors.length > 0) return errors.some((e) => e.field.endsWith('title')) ? 'title' : 'done';
  return validTitle(data['title'] as string) ? undefined : 'title';
}
