import type { HttpMiddleware } from '@putnami/application';
import { layout, Outlet } from '@putnami/web';
import { uidFromCookie } from '../../lib/content';

// The bench's sign-in: the `uid` cookie names the user. A real application resolves the user
// from its session the same way, before the page renders, so the page cache keys on it.
const identity: HttpMiddleware = async (ctx, next) => {
  const uid = uidFromCookie(ctx.headers.get('cookie'));
  if (uid) ctx.user = { kind: 'user', sub: uid } as typeof ctx.user;
  return next();
};

export default layout()
  .use(identity)
  .render(function UserLayout() {
    return <Outlet />;
  });
