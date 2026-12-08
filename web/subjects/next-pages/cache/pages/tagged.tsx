import type { GetStaticProps } from "next";
import { Counter } from "../components/counter";
import { Rows } from "../components/rows";
import { contentVersion, fetchRows, type Row } from "../lib/content";

interface Props {
  version: number;
  items: Row[];
}

// ISR on demand: prerendered at build, with no revalidate time; POST /publish regenerates this
// path with res.revalidate("/tagged"). The Pages Router has no cache tags.
export const getStaticProps: GetStaticProps<Props> = async () => ({
  props: { version: contentVersion(), items: await fetchRows(1000) },
});

export default function TaggedPage({ version, items }: Props) {
  return (
    <>
      <h1>Tagged</h1>
      <p>
        Content version <span id="version">{version}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}
