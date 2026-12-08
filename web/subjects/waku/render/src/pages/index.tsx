export default async function HomePage() {
  return (
    <>
      <h1>Hello SSR</h1>
      <p>This page is rendered on the server for each request.</p>
    </>
  );
}

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
