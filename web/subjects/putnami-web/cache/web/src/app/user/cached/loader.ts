import { loader } from '@putnami/web';
import { fetchRows } from '../../../lib/content';

export default loader().handle(async (ctx) => {
  const uid = (ctx.user?.['sub'] as string | undefined) ?? undefined;
  return { uid, items: uid ? await fetchRows(100, `User ${uid} item`) : [] };
});
