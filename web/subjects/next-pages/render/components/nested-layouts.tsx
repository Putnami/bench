import type { ReactNode } from "react";

export function Level1Layout({ children }: { children: ReactNode }) {
  return (
    <section>
      <h2>Level 1</h2>
      <nav>
        <a href="#l1-1">Link 1</a> <a href="#l1-2">Link 2</a> <a href="#l1-3">Link 3</a> <a href="#l1-4">Link 4</a>{" "}
        <a href="#l1-5">Link 5</a>
      </nav>
      {children}
    </section>
  );
}

export function Level2Layout({ children }: { children: ReactNode }) {
  return (
    <section>
      <h2>Level 2</h2>
      <nav>
        <a href="#l2-1">Link 1</a> <a href="#l2-2">Link 2</a> <a href="#l2-3">Link 3</a> <a href="#l2-4">Link 4</a>{" "}
        <a href="#l2-5">Link 5</a>
      </nav>
      {children}
    </section>
  );
}

export function Level3Layout({ children }: { children: ReactNode }) {
  return (
    <section>
      <h2>Level 3</h2>
      <nav>
        <a href="#l3-1">Link 1</a> <a href="#l3-2">Link 2</a> <a href="#l3-3">Link 3</a> <a href="#l3-4">Link 4</a>{" "}
        <a href="#l3-5">Link 5</a>
      </nav>
      {children}
    </section>
  );
}
