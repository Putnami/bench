import { data } from "react-router";

import type { Route } from "./+types/table";

export function loader({ params }: Route.LoaderArgs) {
  const rows = Number(params.rows);
  if (!Number.isInteger(rows) || rows < 1 || rows > 5000) throw data("Not Found", { status: 404 });
  const items: { id: number; name: string; price: string }[] = [];
  for (let i = 1; i <= rows; i++) items.push({ id: i, name: `Item ${i}`, price: (i * 1.5).toFixed(2) });
  return { rows, items };
}

export default function Table({ loaderData }: Route.ComponentProps) {
  const { rows, items } = loaderData;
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
