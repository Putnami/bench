import { page } from '@putnami/web';

// Static (web/SPEC.md, part B): rendered at build, a document page: no client script. The Cache-Control
// header Next.js sends for a static page, declared: a CDN may keep it. The ETag the documentation shows
// (rendering-modes.md), computed once per document (web/SPEC.md, "Pairs").
export default page()
  .static()
  .cache({ sMaxAge: 31_536_000, etag: true })
  .render(function HomePage() {
    return (
      <>
        <h1>Hello cache</h1>
        <p>The pages of the cache bench.</p>
      </>
    );
  });
