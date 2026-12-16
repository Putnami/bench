import { afterAll, beforeAll, describe, expect, it } from 'bun:test';
import { createTestApp, type TestApp } from '@putnami/application/testing';
import { provision } from '@putnami/database';
import { app } from '../src/main';

const json = { 'Content-Type': 'application/json' };

describe('tasks-api', () => {
  let db: Awaited<ReturnType<typeof provision>>;
  let testApp: TestApp;

  beforeAll(async () => {
    db = await provision();
    testApp = await createTestApp({ app });
  });

  afterAll(async () => {
    await testApp?.stop();
    await db?.cleanup();
  });

  it('answers the health route', async () => {
    const res = await testApp.fetch('/health');
    expect(res.status).toBe(200);
    expect(await res.json()).toEqual({ status: 'ok' });
  });

  it('creates, reads, lists, updates and deletes a task', async () => {
    const created = await testApp.fetch('/tasks', { method: 'POST', headers: json, body: '{"title":"one"}' });
    expect(created.status).toBe(201);
    const task = await created.json();
    expect(task).toMatchObject({ title: 'one', done: false });

    expect((await testApp.fetch(`/tasks/${task.id}`)).status).toBe(200);
    const list = await (await testApp.fetch('/tasks?limit=1')).json();
    expect(list.items[0].id).toBe(task.id);
    const patched = await testApp.fetch(`/tasks/${task.id}`, { method: 'PATCH', headers: json, body: '{"done":true}' });
    expect((await patched.json()).done).toBe(true);
    expect((await testApp.fetch(`/tasks/${task.id}`, { method: 'DELETE' })).status).toBe(204);
    expect((await testApp.fetch(`/tasks/${task.id}`)).status).toBe(404);
  });

  it('rejects invalid input', async () => {
    expect((await testApp.fetch('/tasks', { method: 'POST', headers: json, body: '{"title":""}' })).status).toBe(400);
    expect((await testApp.fetch('/tasks/nope')).status).toBe(400);
    expect((await testApp.fetch('/tasks?limit=0')).status).toBe(400);
  });

  it('checks a batch of items', async () => {
    const items = [
      { title: 'ok' },
      { title: '' },
      { title: 'ok', done: 'yes' },
      { done: true },
      { title: 'ok', done: false },
    ];
    const res = await testApp.fetch('/tasks/check', { method: 'POST', headers: json, body: JSON.stringify({ items }) });
    expect(res.status).toBe(200);
    expect(await res.json()).toEqual({
      accepted: 2,
      rejected: [
        { index: 1, field: 'title' },
        { index: 2, field: 'done' },
        { index: 3, field: 'title' },
      ],
    });
    const bad = await testApp.fetch('/tasks/check', { method: 'POST', headers: json, body: '{"items":3}' });
    expect(bad.status).toBe(400);
  });
});
