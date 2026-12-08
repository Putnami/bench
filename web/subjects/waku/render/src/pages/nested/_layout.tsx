import type { ReactNode } from 'react';

export default async function Level1Layout({ children }: { children: ReactNode }) {
  return (
    <section>
      <h2>Level 1</h2>
      <nav>
        <a href="#l1-1">Link 1</a> <a href="#l1-2">Link 2</a> <a href="#l1-3">Link 3</a> <a href="#l1-4">Link 4</a>{' '}
        <a href="#l1-5">Link 5</a>
      </nav>
      {children}
    </section>
  );
}

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
