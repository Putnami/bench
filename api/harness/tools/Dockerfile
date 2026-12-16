# The harness's tools: wrk (closed loop, peak rate), oha (open loop, fixed rate), Python for the measuring
# wrapper, the start-up poller and the feature probes, the PostgreSQL client for seeding.
# Every version is pinned (harness README, "Pinned versions"): the base image by digest, each Alpine package
# by its exact version, and oha, which no stable Alpine branch ships, by its release binary and the SHA-256
# GitHub records for it. An Alpine security update removes a pinned package version: the build then fails,
# and the pin moves in a commit, never on its own.
FROM alpine:3.25.0@sha256:69447917796609cfd4bc55d0e4989e311549510ca3c5ee4eb768e25dce5f78bc
ARG OHA_VERSION=1.17.0
RUN apk add --no-cache wrk=4.2.0-r4 python3=3.14.11-r0 postgresql17-client=17.12-r1 curl=8.24.0-r0 jq=1.8.2-r0 \
 && case "$(uname -m)" in \
      x86_64) arch=amd64 sum=85c6eb98066b8c8bd513b2dd96fafd8f9863249ea653606bae1ca2e3a75c43d2 ;; \
      aarch64) arch=arm64 sum=0b360c858f6277a5fca691d38adbd2dbc8c344d049ddf1a12fee8a762351ea24 ;; \
      *) echo "no oha binary for $(uname -m)" >&2; exit 1 ;; \
    esac \
 && curl -fsSL -o /usr/local/bin/oha "https://github.com/hatoo/oha/releases/download/v$OHA_VERSION/oha-linux-$arch" \
 && echo "$sum  /usr/local/bin/oha" | sha256sum -c - \
 && chmod +x /usr/local/bin/oha
COPY *.lua *.py *.json /w/
WORKDIR /w
