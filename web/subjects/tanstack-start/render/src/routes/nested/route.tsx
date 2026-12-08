import { createFileRoute, Outlet } from "@tanstack/react-router";

export const Route = createFileRoute("/nested")({
  component: Level1Layout,
});

function Level1Layout() {
  return (
    <section>
      <h2>Level 1</h2>
      <nav>
        <a href="#l1-1">Link 1</a> <a href="#l1-2">Link 2</a> <a href="#l1-3">Link 3</a> <a href="#l1-4">Link 4</a>{" "}
        <a href="#l1-5">Link 5</a>
      </nav>
      <Outlet />
    </section>
  );
}
