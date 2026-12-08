import { useData } from "vike-react/useData";
import { Counter } from "../../components/Counter";
import { Rows } from "../../components/Rows";
import type { Data } from "./+data";

export default function Page() {
  const { items } = useData<Data>();
  return (
    <>
      <h1>Static</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
