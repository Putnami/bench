import { Counter } from '../../components/counter';
import { Rows } from '../../components/rows';
import { cache } from '../../lib/cache';
import { contentVersion, fetchRows } from '../../lib/content';

// Revalidated on demand: the page is dynamic and its content is a cached RSC subtree with no TTL.
// Its key starts with `content`, so POST /publish drops it with `cache.invalidate({ key: ['content'] })`.
async function TaggedContent() {
  const version = contentVersion();
  const items = await fetchRows(1000);
  return (
    <>
      <h1>Tagged</h1>
      <p>
        Content version <span id="version">{version}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}

const { Component } = cache.rsc(TaggedContent, {
  key: () => ['content', 'tagged'],
});

export default Component;

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
