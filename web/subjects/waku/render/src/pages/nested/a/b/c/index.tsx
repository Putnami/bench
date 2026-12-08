export default async function NestedPage() {
  return <h1>Nested</h1>;
}

export const getConfig = async () => {
  return {
    render: 'dynamic',
  } as const;
};
