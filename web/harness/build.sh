#!/usr/bin/env bash
# Build each subject's images on this machine, one per part, tagged web-<subject>-<part>, and record
# the versions, image id and size in $OUT/images/<subject>-<part>.json. A profile with build options
# (profiles/<name>.build) gets its own image per part: web-<subject>-<part>-<name>, <subject>-<part>-<name>.json.
# usage: build.sh [<subject>...]   (default: every subject)
# putnami-web builds with the putnami CLI its workspace pins (putnami.lock.json); the CLI at
# $HOME/.putnami/bin launches the pinned version, and is installed on a machine that has none.
# putnami package builds linux/amd64 by default: the harness asks for the Docker host's architecture.
source "$(dirname "$0")/lib.sh"
mkdir -p "$OUT/images"
[ $# -gt 0 ] || set -- $SUBJECTS
arch=$(docker version -f '{{.Server.Arch}}')

PUTNAMI=$HOME/.putnami/bin/putnami
json_get() { python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(eval(sys.argv[2], {}, {"d": d}))' "$@"; }
putnami_cli() {
  local pin=$1 os cli_arch
  if [ ! -x "$PUTNAMI" ]; then
    os=$(uname -s | tr '[:upper:]' '[:lower:]')
    case $(uname -m) in x86_64 | amd64) cli_arch=amd64 ;; aarch64 | arm64) cli_arch=arm64 ;; *) cli_arch=$(uname -m) ;; esac
    # The exact asset URL: install.sh turns a version X into the tag vX, which the registry does not serve.
    # SHELL=/bin/sh and no ZSH: the installer writes no shell completion for the workstation's shell.
    curl -fsSL https://putnami.dev/install.sh | env -u ZSH -u ZSH_CUSTOM SHELL=/bin/sh PUTNAMI_NO_AGENT_HOSTS=1 \
      PUTNAMI_DOWNLOAD_URL="https://put.putnami.dev/putnami/cli/download?channel=$pin&os=$os&arch=$cli_arch" bash >&2
  fi
}

# main_package <subject>: the package whose version names the subject's release.
main_package() {
  case $(base_of "$1") in
    putnami-web) echo "@putnami/web" ;; next | next-pages | next-cc) echo next ;; react-router) echo react-router ;;
    tanstack-start) echo "@tanstack/react-start" ;; astro) echo astro ;; vike) echo vike ;; waku) echo waku ;;
    react-floor) echo react ;;
  esac
}

for subject in "$@"; do
  for part in $(parts_of "$subject"); do
  for profile in $(profiles_of "$subject"); do
    [ "$profile" = default ] || [ -n "$(build_opts_of "$subject" "$profile")" ] || continue
    dir=$WEB/subjects/$(base_of "$subject")/$part img=$(image_of "$subject" "$part" "$profile") target=$(target_of "$subject")
    opts=$(build_opts_of "$subject" "$profile") name=$subject-$part
    [ "$profile" = default ] || name=$name-$profile
    # The profile's target replaces the subject's. A runtime variant builds the profile's target for its runtime,
    # <profile target>-<runtime>: react-router-bun minimal builds minimal-bun.
    case " $opts " in *" --target "*)
      [ "$subject" = "$(base_of "$subject")" ] || opts=$(echo "$opts" | sed -E "s/--target ([^ ]+)/--target \1-$target/")
      target="" ;;
    esac
    log "build $subject $part${opts:+ $profile}"
    start=$(date +%s)
    # An image left by an earlier build would be measured if this one fails: remove it first.
    docker rmi "$img" >/dev/null 2>&1 || true
    case $(base_of "$subject") in
      putnami-web)
        [ -z "$opts" ] || { echo "putnami package takes no docker build options: $subject/$profile" >&2; exit 1; }
        pin=$(json_get "$dir/putnami.lock.json" 'd["cli"]["version"]')
        putnami_cli "$pin"
        v=$(cd "$dir" && "$PUTNAMI" --version)
        case $v in "putnami $pin"*) ;; *) echo "the workspace runs $v, $pin pinned" >&2; exit 1 ;; esac
        # --no-cache: a task served from the putnami cache loads no image into Docker, so web:bench would be missing.
        (cd "$dir" && PATH="$(dirname "$PUTNAMI"):$PATH" && "$PUTNAMI" install >&2 &&
          "$PUTNAMI" package --projects web --no-cache --docker-load --docker-tag bench --platform "linux/$arch" >&2)
        docker tag web:bench "$img"
        docker rmi web:bench >/dev/null
        version=$(json_get "$dir/package.json" 'd["catalog"]["@putnami/web"]')
        # The image holds one executable compiled by Bun, and no shell: BUN_BE_BUN=1 makes it answer as
        # the bun CLI, so it prints the Bun version it embeds.
        runtime=$(docker run --rm -e BUN_BE_BUN=1 "$img" --version 2>/dev/null || true)
        case $runtime in [0-9]*.[0-9]*) runtime="bun $runtime" ;; *) runtime=unknown ;; esac
        versions="{\"@putnami/web\": \"$version\", \"putnami\": \"$pin\", \"runtime\": \"$runtime\"}" ;;
      *)
        docker build -q ${target:+--target "$target"} $opts -t "$img" "$dir" >/dev/null
        pkg=$(main_package "$subject")
        version=$(json_get "$dir/package.json" "(d.get('dependencies') or {}).get('$pkg') or (d.get('devDependencies') or {}).get('$pkg')")
        runtime=$(docker run --rm --entrypoint sh "$img" -c 'command -v bun >/dev/null && echo "bun $(bun --version)" || echo "node $(node --version)"' 2>/dev/null || echo unknown)
        versions="{\"$pkg\": \"$version\", \"runtime\": \"$runtime\"}" ;;
    esac
    seconds=$(($(date +%s) - start))
    docker image inspect "$img" --format '{"subject": "'"$subject"'", "part": "'"$part"'", "profile": "'"$profile"'", "image": "{{.Id}}", "size_bytes": {{.Size}}, "build_seconds": '"$seconds"', "versions": '"$versions"'}' \
      | python3 -c 'import json,sys; d=json.load(sys.stdin); print(json.dumps(d, indent=1))' >"$OUT/images/$name.json"
    log "  $(json_get "$OUT/images/$name.json" '"%s, %.0f MiB, %d s" % (d["versions"], d["size_bytes"]/2**20, d["build_seconds"])')"
  done
  done
done
