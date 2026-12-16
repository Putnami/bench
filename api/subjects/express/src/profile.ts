export const PROFILES = ["default", "minimal"] as const;
export type Profile = (typeof PROFILES)[number];

/** Reads PROFILE, the bench profile (README, "Profiles"); every profile runs the same image. */
export function parseProfile(value: string | undefined): Profile {
  const profile = value ?? "default";
  if (!(PROFILES as readonly string[]).includes(profile)) {
    throw new Error(`PROFILE must be ${PROFILES.join(", ")}, not ${profile}`);
  }
  return profile as Profile;
}
