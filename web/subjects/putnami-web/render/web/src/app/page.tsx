import { page } from '@putnami/web';

export default page().render(function HomePage() {
  return (
    <>
      <h1>Hello SSR</h1>
      <p>This page is rendered on the server for each request.</p>
    </>
  );
});
