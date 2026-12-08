// The client of the floor's part A: React hydrates the whole document the server rendered, as a framework
// that hydrates every page does. The page data comes from the JSON the server inlined (#data).
import { hydrateRoot } from "react-dom/client";
import { route } from "./app";

const json = document.getElementById("data")?.textContent;
const answer = route(location.pathname, json ? JSON.parse(json) : undefined);
if ("page" in answer) hydrateRoot(document, answer.page);
