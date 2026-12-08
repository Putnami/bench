import { useData } from "vike-react/useData";
import type { Data } from "./+data";

export default function Page() {
  const { rows, items } = useData<Data>();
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
