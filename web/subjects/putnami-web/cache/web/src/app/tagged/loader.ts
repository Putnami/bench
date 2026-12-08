import { loader } from '@putnami/web';
import { contentVersion, fetchRows } from '../../lib/content';

export default loader()
  .static()
  .handle(async () => ({ version: contentVersion(), items: await fetchRows(1000) }));
