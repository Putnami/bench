import { createFileRoute } from "@tanstack/react-router";

export const Route = createFileRoute("/nested/a/b/c")({
  component: NestedPage,
});

function NestedPage() {
  return <h1>Nested</h1>;
}
