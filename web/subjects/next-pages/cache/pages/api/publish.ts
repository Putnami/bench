import type { NextApiRequest, NextApiResponse } from "next";
import { publish } from "../../lib/content";

// Served at /publish through the rewrite in next.config.ts. Publishes a new content version, then
// regenerates /tagged with on-demand ISR: res.revalidate resolves once the new page is in the cache.
export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).end();
  }
  const version = publish();
  await res.revalidate("/tagged");
  return res.status(200).json({ version });
}
