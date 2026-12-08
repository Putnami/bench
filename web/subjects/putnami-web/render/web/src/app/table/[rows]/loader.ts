import { loader } from '@putnami/web';
import { Int, NotFoundException } from '@putnami/runtime';

export interface Row {
  id: number;
  name: string;
  price: string;
}

export default loader()
  .params({ rows: Int })
  .handle(async (ctx) => {
    const rows = ctx.params.rows;
    if (rows < 1 || rows > 5000) throw new NotFoundException('rows out of range');
    const items: Row[] = [];
    for (let i = 1; i <= rows; i++) items.push({ id: i, name: `Item ${i}`, price: (i * 1.5).toFixed(2) });
    return { rows, items };
  });
