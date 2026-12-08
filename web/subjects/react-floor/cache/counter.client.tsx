// The client of the floor's part B: React hydrates the counter alone, an island, the least React needs
// to make one element of a page interactive. The rest of the page stays the server's HTML.
import { hydrateRoot } from "react-dom/client";
import { CounterButton } from "./counter";

for (const root of document.querySelectorAll("[data-island=counter]")) hydrateRoot(root, <CounterButton />);
