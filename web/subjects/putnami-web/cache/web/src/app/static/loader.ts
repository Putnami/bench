import { loader } from '@putnami/web';
import { fetchRows } from '../../lib/content';

// SSG: the loader runs once, at build, and its data is baked into the HTML.
export default loader()
  .static()
  .handle(async () => ({ items: await fetchRows(1000) }));
