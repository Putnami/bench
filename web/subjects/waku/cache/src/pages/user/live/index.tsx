import { getRequest } from 'waku/router/server';
import { Counter } from '../../../components/counter';
import { Rows } from '../../../components/rows';
import { fetchRows, uidFromCookie } from '../../../lib/content';

// The same page with no cache, rendered for every request: the reference the cache is measured against.
export default async function UserLivePage() {
  const uid = uidFromCookie(getRequest().headers.get('cookie'));
  const items = uid ? await fetchRows(100, `User ${uid} item`) : [];
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : 'Hello guest'}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
