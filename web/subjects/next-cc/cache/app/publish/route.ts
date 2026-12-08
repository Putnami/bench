import { revalidateTag } from "next/cache";
import { publish } from "../../lib/content";

// Publishes a new content version and expires the `content` tag at once ({ expire: 0 }, the
// documented form for a webhook that needs the next request to see the change).
export async function POST() {
  const version = publish();
  revalidateTag("content", { expire: 0 });
  return Response.json({ version });
}
