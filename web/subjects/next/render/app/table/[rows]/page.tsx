import { notFound } from "next/navigation";

interface Row {
  id: number;
  name: string;
  price: string;
}

async function loadRows(rows: number): Promise<Row[]> {
  const items: Row[] = [];
  for (let i = 1; i <= rows; i++) items.push({ id: i, name: `Item ${i}`, price: (i * 1.5).toFixed(2) });
  return items;
}

export default async function TablePage({ params }: { params: Promise<{ rows: string }> }) {
  const rows = Number((await params).rows);
  if (!Number.isInteger(rows) || rows < 1 || rows > 5000) notFound();
  const items = await loadRows(rows);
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
