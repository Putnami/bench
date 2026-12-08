import { Suspense } from "react";

function entries(): Promise<number[]> {
  return new Promise((resolve) => setTimeout(() => resolve(Array.from({ length: 50 }, (_, i) => i + 1)), 20));
}

async function Entries() {
  const list = await entries();
  return (
    <ul>
      {list.map((i) => (
        <li key={i}>Entry {i}</li>
      ))}
    </ul>
  );
}

export default function StreamPage() {
  return (
    <>
      <h1>Stream</h1>
      <Suspense fallback={<p>Loading</p>}>
        <Entries />
      </Suspense>
    </>
  );
}
