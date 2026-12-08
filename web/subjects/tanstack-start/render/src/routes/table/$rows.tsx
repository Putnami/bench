import { createFileRoute, notFound } from "@tanstack/react-router";

interface Row {
  id: number;
  name: string;
  price: string;
}

export const Route = createFileRoute("/table/$rows")({
  loader: ({ params }) => {
    const rows = Number(params.rows);
    if (!Number.isInteger(rows) || rows < 1 || rows > 5000) throw notFound();
    const items: Row[] = [];
    for (let i = 1; i <= rows; i++) items.push({ id: i, name: `Item ${i}`, price: (i * 1.5).toFixed(2) });
    return { rows, items };
  },
  component: TablePage,
});

function TablePage() {
  const { rows, items } = Route.useLoaderData();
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
