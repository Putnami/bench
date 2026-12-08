export default async function HomePage() {
  return (
    <>
      <h1>Hello cache</h1>
      <p>The pages of the cache bench.</p>
    </>
  );
}

export const getConfig = async () => {
  return {
    render: 'static',
  } as const;
};
