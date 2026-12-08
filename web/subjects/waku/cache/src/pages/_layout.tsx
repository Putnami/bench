import type { ReactNode } from 'react';

// Static, Waku's default: the layout is the same for every request, so the build renders it once.
export default async function RootLayout({ children }: { children: ReactNode }) {
  return (
    <>
      <title>SSR bench</title>
      <header style={{ display: 'flex', gap: '1rem', padding: '0.5rem 1rem', borderBottom: '1px solid #ddd' }}>
        <strong>SSR bench</strong>
        <nav style={{ display: 'flex', gap: '1rem' }}>
          <a href="/">Home</a>
          <a href="/static">Static</a>
          <a href="/user/cached">User</a>
        </nav>
      </header>
      <main style={{ padding: '1rem' }}>{children}</main>
      <footer style={{ padding: '1rem', color: '#666' }}>Rendered on the server</footer>
    </>
  );
}

export const getConfig = async () => {
  return {
    render: 'static',
  } as const;
};
