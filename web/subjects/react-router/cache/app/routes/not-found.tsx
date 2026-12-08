import { data } from "react-router";

// Splat route: any other URL renders the root ErrorBoundary with a 404.
export function loader() {
  throw data("Not Found", { status: 404 });
}

export default function NotFound() {
  return null;
}
