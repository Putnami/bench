import { page } from '@putnami/web';

export default page().render(function NestedPage() {
  return <h1>Nested</h1>;
});
