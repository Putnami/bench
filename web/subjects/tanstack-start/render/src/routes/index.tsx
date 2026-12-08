import { createFileRoute } from "@tanstack/react-router";

export const Route = createFileRoute("/")({
  component: HomePage,
});

function HomePage() {
  return (
    <>
      <h1>Hello SSR</h1>
      <p>This page is rendered on the server for each request.</p>
    </>
  );
}
