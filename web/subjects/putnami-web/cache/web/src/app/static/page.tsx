import { page, useLoaderData } from '@putnami/web';
import type { Row } from '../../lib/content';
import Counter from '../counter.island';
import { Rows } from '../rows';

// The Cache-Control header Next.js sends for a static page, declared: a CDN may keep it. The ETag the
// documentation shows (rendering-modes.md), computed once per document (web/SPEC.md, "Pairs").
export default page()
  .static()
  .cache({ sMaxAge: 31_536_000, etag: true })
  .render(function StaticPage() {
    const { items } = useLoaderData<{ items: Row[] }>();
    return (
      <>
        <h1>Static</h1>
        <Counter />
        <Rows items={items} />
      </>
    );
  });
