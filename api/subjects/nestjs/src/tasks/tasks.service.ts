import { Inject, Injectable, NotFoundException } from '@nestjs/common';
import { plainToInstance } from 'class-transformer';
import { validateSync } from 'class-validator';
import type pg from 'pg';
import { PG_POOL } from '../database.js';
import { CreateTaskDto, type Task } from './task.dto.js';

type Row = { id: string; title: string; done: boolean; created_at: Date };

const columns = 'id, title, done, created_at';

const toTask = (row: Row): Task => ({
  id: row.id,
  title: row.title,
  done: row.done,
  createdAt: row.created_at.toISOString(),
});

function found(rows: Row[]): Task {
  const row = rows[0];
  if (!row) throw new NotFoundException('task not found');
  return toTask(row);
}

@Injectable()
export class TasksService {
  constructor(@Inject(PG_POOL) private readonly pool: pg.Pool) {}

  async create(title: string, done: boolean): Promise<Task> {
    const { rows } = await this.pool.query<Row>(
      `INSERT INTO tasks (title, done) VALUES ($1, $2) RETURNING ${columns}`,
      [title, done],
    );
    return found(rows);
  }

  async list(limit: number): Promise<Task[]> {
    const { rows } = await this.pool.query<Row>(
      `SELECT ${columns} FROM tasks ORDER BY created_at DESC, id DESC LIMIT $1`,
      [limit],
    );
    return rows.map(toTask);
  }

  async get(id: string): Promise<Task> {
    const { rows } = await this.pool.query<Row>(`SELECT ${columns} FROM tasks WHERE id = $1`, [id]);
    return found(rows);
  }

  async update(id: string, title: string | undefined, done: boolean | undefined): Promise<Task> {
    const { rows } = await this.pool.query<Row>(
      `UPDATE tasks SET title = COALESCE($2, title), done = COALESCE($3, done) WHERE id = $1 RETURNING ${columns}`,
      [id, title ?? null, done ?? null],
    );
    return found(rows);
  }

  async remove(id: string): Promise<void> {
    const { rowCount } = await this.pool.query('DELETE FROM tasks WHERE id = $1', [id]);
    if (!rowCount) throw new NotFoundException('task not found');
  }

  /** Validates each item with the rules of POST /tasks and lists the rejected ones, in index order. */
  check(items: unknown[]) {
    const rejected: { index: number; field: 'title' | 'done' }[] = [];
    items.forEach((item, index) => {
      const errors = validateSync(plainToInstance(CreateTaskDto, item) as object);
      if (errors.length > 0) rejected.push({ index, field: errors[0]?.property === 'done' ? 'done' : 'title' });
    });
    return { accepted: items.length - rejected.length, rejected };
  }
}
