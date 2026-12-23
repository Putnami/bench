#!/usr/bin/env bash
# Build each subject's image on this machine, tagged api-<subject>, and record its versions,
# image id and size in $OUT/images/<subject>.json. putnami-ts builds one image per profile,
# api-putnami-ts-<profile> (lib.sh image_of): its build generates the routes of one server shape, and the
# profile sets the shape. A profile that runs another profile's image (observed) builds none. The harness writes the profile into tasks-api/src/profile.ts before each build,
# and puts it and the regenerated schema/http-routes.json back after.
# usage: build.sh [<subject>...]   (default: every subject)
# putnami-ts builds with the Putnami CLI at PUTNAMI_CLI_VERSION, which its workspace pins in its
# putnami.lock.json (`putnami pin`).
# putnami package builds linux/amd64 by default: the harness asks for the host's architecture.
source "$(dirname "$0")/lib.sh"
PUTNAMI_CLI_VERSION=${PUTNAMI_CLI_VERSION:-0.7.0}
mkdir -p "$OUT/images"
[ $# -gt 0 ] || set -- $SUBJECTS

# The Putnami CLI launcher at $HOME/.putnami/bin, called by its path so no other CLI on PATH runs. In a
# workspace with a pin, it runs the pinned binary and checks its digest. A machine with no launcher gets
# PUTNAMI_CLI_VERSION's; a launcher that does not run the pinned version is refused, never replaced.
PUTNAMI=$HOME/.putnami/bin/putnami
putnami_cli() {
  local dir=$1 want=$PUTNAMI_CLI_VERSION pin v
  pin=$(json_get "$dir/putnami.lock.json" 'd.get("cli", {}).get("version")')
  [ "$pin" = "$want" ] || { echo "$dir pins putnami $pin, $want expected (putnami pin $want)" >&2; return 1; }
  if [ ! -x "$PUTNAMI" ]; then
    # The exact asset URL: install.sh turns a version X into the tag vX, which the registry does not serve.
    local os arch
    os=$(uname -s | tr '[:upper:]' '[:lower:]')
    case $(uname -m) in x86_64 | amd64) arch=amd64 ;; aarch64 | arm64) arch=arm64 ;; *) arch=$(uname -m) ;; esac
    # SHELL=/bin/sh and no ZSH: the installer writes no shell completion for the workstation's shell.
    curl -fsSL https://putnami.dev/install.sh | env -u ZSH -u ZSH_CUSTOM SHELL=/bin/sh PUTNAMI_NO_AGENT_HOSTS=1 \
      PUTNAMI_DOWNLOAD_URL="https://put.putnami.dev/putnami/cli/download?channel=$want&os=$os&arch=$arch" bash >&2
  fi
  v=$(cd "$dir" && "$PUTNAMI" --version | awk '{ print $2 }')
  [ "$v" = "$want" ] || { echo "putnami $v runs in $dir, $want pinned" >&2; return 1; }
  cli=$v
}

# putnami_package <workspace>: install, then package tasks-api as the image tasks-api:bench, for the
# Docker host's architecture.
putnami_package() {
  (cd "$1" && PATH="$(dirname "$PUTNAMI"):$PATH" && "$PUTNAMI" install >&2 &&
    "$PUTNAMI" package --projects tasks-api --docker-load --docker-tag bench \
      --platform "linux/$(docker version -f '{{.Server.Arch}}')" >&2)
}

json_get() { python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(eval(sys.argv[2], {}, {"d": d}))' "$@"; }

for subject in "$@"; do
  dir=$API/subjects/$subject img=$(image_of "$subject")
  log "build $subject"
  start=$(date +%s)
  case $subject in
    bun | elysia | hono | nestjs | express | fastify) docker build -q -t "$img" "$dir" >/dev/null ;;
    putnami-ts)
      putnami_cli "$dir"
      # The profile goes into src/profile.ts, and each build regenerates the committed schema/http-routes.json
      # for its server shape: both are put back after the builds, failures included.
      profile_file=$dir/tasks-api/src/profile.ts routes_file=$dir/tasks-api/schema/http-routes.json
      cp "$profile_file" "$OUT/images/profile.ts.orig"; cp "$routes_file" "$OUT/images/http-routes.json.orig"
      restore() { cp "$OUT/images/profile.ts.orig" "$profile_file"; cp "$OUT/images/http-routes.json.orig" "$routes_file"; }
      trap restore EXIT
      for profile in $(profiles_of "$subject"); do
        [ "$(image_of "$subject" "$profile")" = "api-$subject-$profile" ] || continue
        sed -i.bak "s/^export const builtProfile: string | undefined = .*;/export const builtProfile: string | undefined = '$profile';/" "$profile_file"
        rm -f "$profile_file.bak"
        grep -q "= '$profile';" "$profile_file" || { echo "could not write the profile into $profile_file" >&2; exit 1; }
        putnami_package "$dir"
        docker tag tasks-api:bench "$(image_of "$subject" "$profile")" && docker rmi tasks-api:bench >/dev/null
      done
      restore; rm -f "$OUT/images/profile.ts.orig" "$OUT/images/http-routes.json.orig"; trap - EXIT
      img=$(image_of "$subject" default) ;;
    *) echo "unknown subject $subject" >&2; exit 1 ;;
  esac
  seconds=$(($(date +%s) - start))
  case $subject in
    bun) versions="{\"bun\": \"$(sed -n 's/^FROM oven\/bun:\([0-9.]*\)@[^ ]* AS build/\1/p' "$dir/Dockerfile")\"}" ;;
    elysia) versions="{\"elysia\": \"$(json_get "$dir/package.json" 'd["dependencies"]["elysia"]')\", \"bun\": \"$(sed -n 's/^FROM oven\/bun:\([0-9.]*\)@[^ ]* AS build/\1/p' "$dir/Dockerfile")\"}" ;;
    hono) versions="{\"hono\": \"$(json_get "$dir/package.json" 'd["dependencies"]["hono"]')\", \"bun\": \"$(sed -n 's/^FROM oven\/bun:\([0-9.]*\)@[^ ]* AS build/\1/p' "$dir/Dockerfile")\"}" ;;
    nestjs) versions="{\"@nestjs/core\": \"$(json_get "$dir/package.json" 'd["dependencies"]["@nestjs/core"]')\", \"node\": \"$(sed -n 's/^FROM node:\([0-9.]*\)@[^ ]* AS build/\1/p' "$dir/Dockerfile")\"}" ;;
    express | fastify) versions="{\"$subject\": \"$(json_get "$dir/package.json" "d['dependencies']['$subject']")\", \"pg\": \"$(json_get "$dir/package.json" 'd["dependencies"]["pg"]')\", \"node\": \"$(sed -n 's/^FROM node:\([0-9.]*\)@[^ ]* AS build/\1/p' "$dir/Dockerfile")\"}" ;;
    putnami-ts) versions="{\"@putnami/application\": \"$(json_get "$dir/package.json" 'd["catalog"]["@putnami/application"]')\", \"putnami\": \"$cli\", \"bun\": \"$(json_get "$dir/putnami.lock.json" 'd["toolchains"]["bun"]["version"]')\"}" ;;
  esac
  docker image inspect "$img" --format '{"subject": "'"$subject"'", "image": "{{.Id}}", "size_bytes": {{.Size}}, "build_seconds": '"$seconds"', "versions": '"$versions"'}' \
    | python3 -c 'import json,sys; d=json.load(sys.stdin); print(json.dumps(d, indent=1))' >"$OUT/images/$subject.json"
  if [ "$subject" = putnami-ts ]; then
    # One image per profile: record each one's id beside the default's.
    for profile in $(profiles_of "$subject"); do
      echo "$profile $(docker image inspect "$(image_of "$subject" "$profile")" --format '{{.Id}}')"
    done | python3 -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d["images"]=dict(l.split() for l in sys.stdin); json.dump(d, open(p, "w"), indent=1)' "$OUT/images/$subject.json"
  fi
  log "  $(json_get "$OUT/images/$subject.json" '"%s, %.0f MiB, %d s" % (d["versions"], d["size_bytes"]/2**20, d["build_seconds"])')"
done
