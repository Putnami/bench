import vikeReact from "vike-react/config";
import type { Config } from "vike/types";

export default {
  // https://vike.dev/title (vike-react's head API; `lang` defaults to "en")
  title: "SSR bench",
  extends: [vikeReact],
} satisfies Config;
