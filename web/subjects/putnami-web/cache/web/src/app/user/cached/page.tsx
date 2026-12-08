import { page, useLoaderData } from '@putnami/web';
import type { Row } from '../../../lib/content';
import Counter from '../../counter.island';
import { Rows } from '../../rows';

// Per-user page cached on the server for 60 s. The default key carries the user's identity,
// so each user gets their own entry and no user is served another's page. The browser may keep it
// (private) but asks again each time (no-cache). No ETag (web/SPEC.md, "Pairs").
export default page()
  .cache({ ttl: 60_000, cacheControl: 'private, no-cache' })
  .render(function UserCachedPage() {
    const { uid, items } = useLoaderData<{ uid?: string; items: Row[] }>();
    return (
      <>
        <h1>{uid ? `Hello user ${uid}` : 'Hello guest'}</h1>
        <Counter />
        <Rows items={items} />
      </>
    );
  });
