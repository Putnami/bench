import { Lang, layout, Outlet, Title } from '@putnami/web';

export default layout().render(function RootLayout() {
  return (
    <>
      <Title>SSR bench</Title>
      <Lang lang='en' />
      <header style={{ display: 'flex', gap: '1rem', padding: '0.5rem 1rem', borderBottom: '1px solid #ddd' }}>
        <strong>SSR bench</strong>
        <nav style={{ display: 'flex', gap: '1rem' }}>
          <a href='/'>Home</a>
          <a href='/table/100'>Table</a>
          <a href='/nested/a/b/c'>Nested</a>
        </nav>
      </header>
      <main style={{ padding: '1rem' }}>
        <Outlet />
      </main>
      <footer style={{ padding: '1rem', color: '#666' }}>Rendered on the server</footer>
    </>
  );
});
