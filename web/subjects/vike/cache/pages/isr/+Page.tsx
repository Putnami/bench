import { useData } from "vike-react/useData";
import { Counter } from "../../components/Counter";
import { Rows } from "../../components/Rows";
import type { Data } from "./+data";

export default function Page() {
  const { generatedAt, items } = useData<Data>();
  return (
    <>
      <h1>ISR</h1>
      <p>
        Generated at <span id="generated-at">{generatedAt}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}
