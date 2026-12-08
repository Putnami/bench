import { createFileRoute } from "@tanstack/react-router";

// Static: prerendered at build (vite.config.ts).
export const Route = createFileRoute("/")({
  component: HomePage,
});

function HomePage() {
  return (
    <>
      <h1>Hello cache</h1>
      <p>The pages of the cache bench.</p>
    </>
  );
}
