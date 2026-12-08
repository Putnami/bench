# The harness's tools: wrk (closed loop, peak rate), oha (open loop, fixed rate), and Python for the
# measuring wrapper, the probes, the parity and cache checks and the start-up poller.
FROM alpine:3.22
RUN apk add --no-cache wrk python3 curl \
 && apk add --no-cache oha --repository=https://dl-cdn.alpinelinux.org/alpine/edge/testing
COPY *.lua *.py /w/
WORKDIR /w
