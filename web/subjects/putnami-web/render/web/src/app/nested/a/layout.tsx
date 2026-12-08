import { layout, Outlet } from '@putnami/web';

export default layout().render(function Level2Layout() {
  return (
    <section>
      <h2>Level 2</h2>
      <nav>
        <a href='#l2-1'>Link 1</a> <a href='#l2-2'>Link 2</a> <a href='#l2-3'>Link 3</a> <a href='#l2-4'>Link 4</a>{' '}
        <a href='#l2-5'>Link 5</a>
      </nav>
      <Outlet />
    </section>
  );
});
