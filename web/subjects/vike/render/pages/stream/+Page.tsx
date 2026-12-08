// As vike-react's own streaming example: Suspense around a component that reads its data with
// react-streaming's useAsync, which streams the value to the client for hydration.
import { Suspense } from "react";
import { useAsync } from "react-streaming";

function entries(): Promise<number[]> {
  return new Promise((resolve) => setTimeout(() => resolve(Array.from({ length: 50 }, (_, i) => i + 1)), 20));
}

function Entries() {
  const list = useAsync(["stream-entries"], entries);
  return (
    <ul>
      {list.map((i) => (
        <li key={i}>Entry {i}</li>
      ))}
    </ul>
  );
}

export default function Page() {
  return (
    <>
      <h1>Stream</h1>
      <Suspense fallback={<p>Loading</p>}>
        <Entries />
      </Suspense>
    </>
  );
}
