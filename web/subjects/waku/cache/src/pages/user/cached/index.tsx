import { getRequest } from 'waku/router/server';
import { Counter } from '../../../components/counter';
import { Rows } from '../../../components/rows';
import { cache } from '../../../lib/cache';
import { fetchRows, uidFromCookie } from '../../../lib/content';

// Per user: the page is dynamic and reads the `uid` cookie from the request. The user's content is a
// cached RSC subtree for 60 s whose key holds the user, so one user's entry never serves another.
async function UserContent({ uid }: { uid: string | undefined }) {
  const items = uid ? await fetchRows(100, `User ${uid} item`) : [];
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : 'Hello guest'}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}

const { Component: CachedUserContent } = cache.rsc(UserContent, {
  key: ({ uid }) => ['user', uid ?? 'guest'],
  ttl: 60_000,
});

export default async function UserCachedPage() {
  const uid = uidFromCookie(getRequest().headers.get('cookie'));
  return <CachedUserContent uid={uid} />;
}

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
