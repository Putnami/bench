// No data fetching method: Automatic Static Optimization prerenders the page at build.
export default function HomePage() {
  return (
    <>
      <h1>Hello cache</h1>
      <p>The pages of the cache bench.</p>
    </>
  );
}
