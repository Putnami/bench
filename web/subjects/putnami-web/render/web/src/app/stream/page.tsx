import { use } from 'react';
import { page, Suspense } from '@putnami/web';

function entries(): Promise<number[]> {
  return new Promise((resolve) => setTimeout(() => resolve(Array.from({ length: 50 }, (_, i) => i + 1)), 20));
}

function Entries({ data }: { data: Promise<number[]> }) {
  const list = use(data);
  return (
    <ul>
      {list.map((i) => (
        <li key={i}>Entry {i}</li>
      ))}
    </ul>
  );
}

export default page().render(function StreamPage() {
  const data = entries();
  return (
    <>
      <h1>Stream</h1>
      <Suspense fallback={<p>Loading</p>}>
        <Entries data={data} />
      </Suspense>
    </>
  );
});
