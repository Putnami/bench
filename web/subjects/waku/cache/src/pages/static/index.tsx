import { Counter } from '../../components/counter';
import { Rows } from '../../components/rows';
import { fetchRows } from '../../lib/content';

// Static: the build renders the page once, with its root and layout, into dist/public/static/index.html.
export default async function StaticPage() {
  const items = await fetchRows(1000);
  return (
    <>
      <h1>Static</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}

export const getConfig = async () => {
  return {
    render: 'static',
  } as const;
};
