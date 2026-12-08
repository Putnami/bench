import { useData } from "vike-react/useData";
import { Counter } from "../../../components/Counter";
import { Rows } from "../../../components/Rows";
import type { Data } from "./+data";

export default function Page() {
  const { uid, items } = useData<Data>();
  return (
    <>
      <h1>{uid ? `Hello user ${uid}` : "Hello guest"}</h1>
      <Counter />
      <Rows items={items} />
    </>
  );
}
