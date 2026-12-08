// The server entry of the subject waku-bun (METHOD.md, section 2), as the Waku README shows it under "Bun (experimental)":
// the file-system router behind Waku's Bun adapter. The Dockerfile's bun-build stage copies it to src/waku.server.tsx.
import { fsRouter } from 'waku';
import adapter from 'waku/adapters/bun';

export default adapter(fsRouter(import.meta.glob('./pages/**/*.{tsx,ts}')));
