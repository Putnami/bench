import type { ReactNode } from 'react';

export default function Section({ n, children }: { n: number; children?: ReactNode }) {
  return (
    <section>
      <h2>Level {n}</h2>
      <nav>
        <a href={`#l${n}-1`}>Link 1</a> <a href={`#l${n}-2`}>Link 2</a> <a href={`#l${n}-3`}>Link 3</a>{' '}
        <a href={`#l${n}-4`}>Link 4</a> <a href={`#l${n}-5`}>Link 5</a>
      </nav>
      {children}
    </section>
  );
}
