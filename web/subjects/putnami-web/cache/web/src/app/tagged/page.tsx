import { page, useLoaderData } from '@putnami/web';
import type { Row } from '../../lib/content';
import Counter from '../counter.island';
import { Rows } from '../rows';

// ISR on demand: served from the cache until POST /publish revalidates the `content` tag. The
// Cache-Control header is the one Next.js sends for the same page, declared; the ETag the documentation
// shows (rendering-modes.md), computed once per document (web/SPEC.md, "Pairs").
export default page()
  .static({ revalidate: { tags: ['content'] } })
  .cache({ sMaxAge: 31_536_000, etag: true })
  .render(function TaggedPage() {
    const { version, items } = useLoaderData<{ version: number; items: Row[] }>();
    return (
      <>
        <h1>Tagged</h1>
        <p>
          Content version <span id='version'>{version}</span>
        </p>
        <Counter />
        <Rows items={items} />
      </>
    );
  });
