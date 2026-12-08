import type { GetStaticProps } from "next";
import { Counter } from "../components/counter";
import { Rows } from "../components/rows";
import { fetchRows, type Row } from "../lib/content";

interface Props {
  items: Row[];
}

// Static: getStaticProps without revalidate runs once, at build; every request gets the prerendered page.
export const getStaticProps: GetStaticProps<Props> = async () => ({ props: { items: await fetchRows(1000) } });

export default function StaticPage({ items }: Props) {
  return (
    <>
      <h1>Static</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
