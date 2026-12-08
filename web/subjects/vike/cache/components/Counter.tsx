import { useState } from "react";

// The page's one interactive element: the functional check clicks it to prove the page hydrated.
// vike-react hydrates the whole page, so a plain component is enough.
export function Counter() {
  const [n, setN] = useState(0);
  return (
    <button type="button" id="counter" onClick={() => setN((v) => v + 1)}>
      Clicked {n}
    </button>
  );
}
