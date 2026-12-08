import type { GetServerSideProps } from "next";

// The Pages Router does not stream server data through Suspense: getServerSideProps resolves before
// the page renders, so the 20 ms list is awaited here and the page is sent whole (see README.md).
function entries(): Promise<number[]> {
  return new Promise((resolve) => setTimeout(() => resolve(Array.from({ length: 50 }, (_, i) => i + 1)), 20));
}

interface Props {
  list: number[];
}

export const getServerSideProps: GetServerSideProps<Props> = async () => ({ props: { list: await entries() } });

export default function StreamPage({ list }: Props) {
  return (
    <>
      <h1>Stream</h1>
      <ul>
        {list.map((i) => (
          <li key={i}>Entry {i}</li>
        ))}
      </ul>
    </>
  );
}
