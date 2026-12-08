import { loader } from '@putnami/web';
import { fetchRows } from '../../lib/content';

export default loader()
  .static()
  .handle(async () => ({ generatedAt: Date.now(), items: await fetchRows(1000) }));
