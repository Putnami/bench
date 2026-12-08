import { endpoint } from '@putnami/application';
import { revalidateTag } from '@putnami/web';
import { publish } from '../../lib/content';

// Publishes a new content version and revalidates the pages tagged `content`.
export default endpoint(async () => {
  const version = publish();
  await revalidateTag('content');
  return { version };
});
