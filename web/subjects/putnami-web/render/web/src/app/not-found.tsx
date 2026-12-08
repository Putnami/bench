import { notFound } from '@putnami/web';

export default notFound().render(function NotFoundPage() {
  return <h1>Not found</h1>;
});
