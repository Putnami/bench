export const GET = async (): Promise<Response> => {
  return new Response('ok', { headers: { 'content-type': 'text/plain' } });
};
