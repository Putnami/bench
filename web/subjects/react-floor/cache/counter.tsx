// The counter of part B, the page's one interactive element: a React component, rendered on the server in
// app.tsx and hydrated in the browser by counter.client.tsx.
import { useState } from "react";

export function CounterButton() {
  const [clicks, setClicks] = useState(0);
  return (
    <button type="button" id="counter" onClick={() => setClicks(clicks + 1)}>
      Clicked {clicks}
    </button>
  );
}
