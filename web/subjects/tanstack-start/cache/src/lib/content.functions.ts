import { createServerFn } from "@tanstack/react-start";
import { getRequestHeader } from "@tanstack/react-start/server";
import { contentVersion, fetchRows, uidFromCookie } from "./content";

// The pages read their data through server functions, the documented way to reach a database from
// TanStack Start. A route loader calls them; during the server render the call runs in process.

export const getRows = createServerFn({ method: "GET" }).handler(async () => ({ items: await fetchRows(1000) }));

export const getIsrContent = createServerFn({ method: "GET" }).handler(async () => ({
  generatedAt: Date.now(),
  items: await fetchRows(1000),
}));

export const getTaggedContent = createServerFn({ method: "GET" }).handler(async () => ({
  version: contentVersion(),
  items: await fetchRows(1000),
}));

// The user is the `uid` cookie of the request.
export const getUserContent = createServerFn({ method: "GET" }).handler(async () => {
  const uid = uidFromCookie(getRequestHeader("cookie"));
  return { uid, items: uid ? await fetchRows(100, `User ${uid} item`) : [] };
});
