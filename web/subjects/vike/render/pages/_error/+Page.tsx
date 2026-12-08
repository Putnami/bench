import { usePageContext } from "vike-react/usePageContext";

export default function Page() {
  const { is404, abortStatusCode } = usePageContext();
  return <h1>{is404 || abortStatusCode === 404 ? "Not found" : "Something went wrong"}</h1>;
}
