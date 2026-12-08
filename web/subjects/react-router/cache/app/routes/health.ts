// A resource route: no default export, so no document and no layout.
export function loader() {
  return new Response("ok", { headers: { "content-type": "text/plain" } });
}
