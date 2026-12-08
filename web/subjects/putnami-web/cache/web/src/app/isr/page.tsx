import { page, useLoaderData } from '@putnami/web';
import type { Row } from '../../lib/content';
import Counter from '../counter.island';
import { Rows } from '../rows';

// ISR on time: served from the cache, rendered again once 5 s have passed. The Cache-Control header is
// the one Next.js sends for the same page, declared; the ETag the documentation shows (rendering-modes.md),
// computed once per document (web/SPEC.md, "Pairs").
export default page()
  .static({ revalidate: 5 })
  .cache({ sMaxAge: 5, staleWhileRevalidate: 31_535_995, etag: true })
  .render(function IsrPage() {
    const { generatedAt, items } = useLoaderData<{ generatedAt: number; items: Row[] }>();
    return (
      <>
        <h1>ISR</h1>
        <p>
          Generated at <span id='generated-at'>{generatedAt}</span>
        </p>
        <Counter />
        <Rows items={items} />
      </>
    );
  });
