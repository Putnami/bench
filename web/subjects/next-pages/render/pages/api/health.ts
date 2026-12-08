import type { NextApiRequest, NextApiResponse } from "next";

// Served at /health through the rewrite in next.config.ts: API routes live under /api in the Pages Router.
export default function handler(_req: NextApiRequest, res: NextApiResponse) {
  res.setHeader("content-type", "text/plain");
  res.status(200).send("ok");
}
