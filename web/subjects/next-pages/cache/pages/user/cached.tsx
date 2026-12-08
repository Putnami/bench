import type { GetServerSideProps } from "next";
import { Counter } from "../../components/counter";
import { Rows } from "../../components/rows";
import { fetchRows, type Row, uidFromCookie } from "../../lib/content";

interface Props {
  uid: string | null;
  items: Row[];
}

// Per-user page: the Pages Router has no per-user cache (no data cache, and ISR caches one page per
// path for every user), so getServerSideProps reads the cookie and the page renders for every request.
export const getServerSideProps: GetServerSideProps<Props> = async ({ req }) => {
  const uid = uidFromCookie(req.headers.cookie);
  return { props: { uid: uid ?? null, items: uid ? await fetchRows(100, `User ${uid} item`) : [] } };
};

export default function UserCachedPage({ uid, items }: Props) {
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
