import type { GetServerSideProps } from "next";

interface Row {
  id: number;
  name: string;
  price: string;
}

interface Props {
  rows: number;
  items: Row[];
}

async function loadRows(rows: number): Promise<Row[]> {
  const items: Row[] = [];
  for (let i = 1; i <= rows; i++) items.push({ id: i, name: `Item ${i}`, price: (i * 1.5).toFixed(2) });
  return items;
}

export const getServerSideProps: GetServerSideProps<Props, { rows: string }> = async ({ params }) => {
  const rows = Number(params?.rows);
  if (!Number.isInteger(rows) || rows < 1 || rows > 5000) return { notFound: true };
  return { props: { rows, items: await loadRows(rows) } };
};

export default function TablePage({ rows, items }: Props) {
  return (
    <>
      <h1>Table {rows}</h1>
      <table>
        <thead>
          <tr>
            <th>Id</th>
            <th>Name</th>
            <th>Price</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id}>
              <td>{item.id}</td>
              <td>{item.name}</td>
              <td>{item.price}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
