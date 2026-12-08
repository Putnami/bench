import { publish } from "../lib/content";

// A resource route (an action, no component): POST /publish answers JSON, not a document.
// React Router keeps no server cache to revalidate: /tagged renders for every request and shows
// the new version at the next one.
export function action() {
  return Response.json({ version: publish() });
}
