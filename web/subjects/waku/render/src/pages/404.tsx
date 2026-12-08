export default async function NotFoundPage() {
  return <h1>Not found</h1>;
}

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
