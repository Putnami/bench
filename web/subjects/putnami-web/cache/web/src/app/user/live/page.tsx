import { page, useLoaderData } from '@putnami/web';
import type { Row } from '../../../lib/content';
import Counter from '../../counter.island';
import { Rows } from '../../rows';

// The same page, rendered for every request: the reference the cache is measured against.
export default page().render(function UserLivePage() {
  const { uid, items } = useLoaderData<{ uid?: string; items: Row[] }>();
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : 'Hello guest'}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
});
