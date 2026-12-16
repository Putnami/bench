// The bench profile this build serves (README, "Image"). The harness writes it before it builds each
// profile's image, so the routes the build generates are those of that profile's server. Undefined reads
// PROFILE at start-up, and a profile other than the build's serves the compiled routes.
export const builtProfile: string | undefined = undefined;
