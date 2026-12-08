import type { GetStaticProps } from "next";
import { Counter } from "../components/counter";
import { Rows } from "../components/rows";
import { fetchRows, type Row } from "../lib/content";

interface Props {
  generatedAt: number;
  items: Row[];
}

// ISR on time: prerendered at build, then served from the ISR cache; the first request after 5 s
// still gets the cached page and starts a regeneration in the background.
export const getStaticProps: GetStaticProps<Props> = async () => {
  const generatedAt = Date.now();
  return { props: { generatedAt, items: await fetchRows(1000) }, revalidate: 5 };
};

export default function IsrPage({ generatedAt, items }: Props) {
  return (
    <>
      <h1>ISR</h1>
      <p>
        Generated at <span id="generated-at">{generatedAt}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}
