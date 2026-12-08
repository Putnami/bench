import { page, useLoaderData } from '@putnami/web';
import type { Row } from './loader';

export default page().render(function TablePage() {
  const { rows, items } = useLoaderData<{ rows: number; items: Row[] }>();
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
});
