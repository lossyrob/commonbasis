#!/bin/sh
set -eu
docker run --rm --network none --hostname localhost --pull never --cap-drop ALL \
 --security-opt=no-new-privileges --user 65534:65534 --read-only --memory 3400m --cpus 4 --pids-limit 256 \
 --tmpfs /tmp:rw,exec,nosuid,size=2100m \
 -e HOME=/tmp -e GOCACHE=/tmp/cache -e CGO_ENABLED=0 -e GOTOOLCHAIN=local -e GOROOT=/go \
 -e GOPROXY=off -e GOWORK=/src/go.work -e GOSUMDB=off -e GOMAXPROCS=4 \
 -v "$PWD/platform/kubernetes:/src:ro" -v "$PWD/probe:/probe:ro" -v "$GO_SDK:/go:ro" -w /src \
 eclipse-temurin@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9 \
 /go/bin/go run -buildvcs=false -mod=vendor /probe/verify.go
