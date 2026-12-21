#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
IMAGE="ttss-tv3:debian12"
DOCKER_BIN="${DOCKER_BIN:-$(command -v docker || true)}"
if [ -z "$DOCKER_BIN" ] && [ -x /Applications/Docker.app/Contents/Resources/bin/docker ]; then
  DOCKER_BIN=/Applications/Docker.app/Contents/Resources/bin/docker
fi
[ -n "$DOCKER_BIN" ] || { echo "Không thấy Docker CLI; cài Docker hoặc đặt DOCKER_BIN." >&2; exit 2; }
if [ "${1:-}" = build ]; then
  exec "$DOCKER_BIN" build -t "$IMAGE" -f "$ROOT/scripts/tv3/Dockerfile" "$ROOT/scripts/tv3"
fi
if [ "${1:-}" = day2 ]; then
  shift
  exec "$DOCKER_BIN" run --rm --init -v "$ROOT:/work" -w /work "$IMAGE" python3 scripts/tv3/day2.py "$@"
fi
if [ "${1:-}" = day3 ]; then
  shift
  exec "$DOCKER_BIN" run --rm --init -v "$ROOT:/work" -w /work "$IMAGE" python3 scripts/tv3/day3.py "$@"
fi
if [ "${1:-}" = day4 ]; then
  shift
  exec "$DOCKER_BIN" run --rm --init -v "$ROOT:/work" -w /work "$IMAGE" python3 scripts/tv3/day4.py "$@"
fi
exec "$DOCKER_BIN" run --rm --init -v "$ROOT:/work" -w /work "$IMAGE" python3 scripts/tv3/day1.py "$@"
