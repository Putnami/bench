import type { ReactNode } from 'react';

export default async function Level3Layout({ children }: { children: ReactNode }) {
  return (
    <section>
      <h2>Level 3</h2>
      <nav>
        <a href="#l3-1">Link 1</a> <a href="#l3-2">Link 2</a> <a href="#l3-3">Link 3</a> <a href="#l3-4">Link 4</a>{' '}
        <a href="#l3-5">Link 5</a>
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
