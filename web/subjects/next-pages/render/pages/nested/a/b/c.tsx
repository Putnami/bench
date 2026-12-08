import type { GetServerSideProps } from "next";
import type { ReactElement } from "react";
import { Level1Layout, Level2Layout, Level3Layout } from "../../../../components/nested-layouts";
import type { NextPageWithLayout } from "../../../_app";

export const getServerSideProps: GetServerSideProps = async () => ({ props: {} });

const NestedPage: NextPageWithLayout = () => <h1>Nested</h1>;

// The Pages Router has no nested layout files: the docs' per-page layout pattern composes them here.
NestedPage.getLayout = (page: ReactElement) => (
  <Level1Layout>
    <Level2Layout>
      <Level3Layout>{page}</Level3Layout>
    </Level2Layout>
  </Level1Layout>
);

export default NestedPage;
