# The harness's tools: wrk (closed loop, peak rate), oha (open loop, fixed rate), and Python for the
# measuring wrapper, the probes, the parity and cache checks and the start-up poller.
# Every version is pinned, so the image a campaign builds is the one its manifest records (web/harness/README.md,
# "Pinned versions"):
# - the base by digest: Python 3.12.13 on Alpine 3.22, an official image that a moving repository cannot change;
# - wrk and LuaJIT, its only package not in the base, by exact Alpine 3.22 version. An Alpine mirror keeps the
#   newest build of a package only: if one of these is replaced, the build fails, and the pin moves with a new campaign;
# - oha by release and SHA-256: the static (musl) binary of its GitHub release, for the build's architecture.
FROM python:3.12.13-alpine3.22@sha256:a190708a2dec1bd18b1decb539f8e8f5407abaa9bf39cacda583f7f8c11db322
ARG TARGETARCH
ARG OHA_VERSION=1.17.0
ARG OHA_SHA256_AMD64=85c6eb98066b8c8bd513b2dd96fafd8f9863249ea653606bae1ca2e3a75c43d2
ARG OHA_SHA256_ARM64=0b360c858f6277a5fca691d38adbd2dbc8c344d049ddf1a12fee8a762351ea24
RUN apk add --no-cache wrk=4.2.0-r2 luajit=2.1_p20240815-r1
RUN case "$TARGETARCH" in \
      amd64) sum=$OHA_SHA256_AMD64 ;; \
      arm64) sum=$OHA_SHA256_ARM64 ;; \
      *) echo "no oha binary for $TARGETARCH" >&2; exit 1 ;; \
    esac \
 && wget -q -O /usr/local/bin/oha "https://github.com/hatoo/oha/releases/download/v$OHA_VERSION/oha-linux-$TARGETARCH" \
 && echo "$sum  /usr/local/bin/oha" | sha256sum -c - \
 && chmod +x /usr/local/bin/oha
COPY *.lua *.py /w/
WORKDIR /w
