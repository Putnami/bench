import { useState } from 'react';
import { island } from '@putnami/web';

// The page's one interactive element: the functional check clicks it to prove the page hydrated.
function Counter() {
  const [n, setN] = useState(0);
  return (
    <button type='button' id='counter' onClick={() => setN((v) => v + 1)}>
      Clicked {n}
    </button>
  );
}

export default island().render(Counter);
