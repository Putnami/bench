import { useState } from 'react';

// The page's one interactive element: a React island, hydrated with `client:load`.
export default function Counter() {
  const [n, setN] = useState(0);
  return (
    <button type="button" id="counter" onClick={() => setN((v) => v + 1)}>
      Clicked {n}
    </button>
  );
}
