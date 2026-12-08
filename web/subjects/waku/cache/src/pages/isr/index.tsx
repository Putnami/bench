import { Counter } from '../../components/counter';
import { Rows } from '../../components/rows';
import { cache } from '../../lib/cache';
import { fetchRows } from '../../lib/content';

// Revalidated on time: the page is dynamic and its content is a cached RSC subtree with a 5 s TTL.
// Once the entry has expired, the next request renders it again and stores the new subtree.
async function IsrContent() {
  const generatedAt = Date.now();
  const items = await fetchRows(1000);
  return (
    <>
      <h1>ISR</h1>
      <p>
        Generated at <span id="generated-at">{generatedAt}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}

const { Component } = cache.rsc(IsrContent, {
  key: () => ['isr'],
  ttl: 5_000,
});

export default Component;

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
