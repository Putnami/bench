import { useData } from "vike-react/useData";
import { Counter } from "../../components/Counter";
import { Rows } from "../../components/Rows";
import type { Data } from "./+data";

export default function Page() {
  const { version, items } = useData<Data>();
  return (
    <>
      <h1>Tagged</h1>
      <p>
        Content version <span id="version">{version}</span>
      </p>
      <Counter />
      <Rows items={items} />
    </>
  );
}
