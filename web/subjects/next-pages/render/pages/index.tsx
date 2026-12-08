import type { GetServerSideProps } from "next";

// getServerSideProps keeps the page out of Automatic Static Optimization: it renders for each request.
export const getServerSideProps: GetServerSideProps = async () => ({ props: {} });

export default function HomePage() {
  return (
    <>
      <h1>Hello SSR</h1>
      <p>This page is rendered on the server for each request.</p>
    </>
  );
}
