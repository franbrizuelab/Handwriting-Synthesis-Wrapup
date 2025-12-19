#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="${IMAGE_NAME:-handwriting-synthesis:tf1}"
ENGINE="${ENGINE:-}"

if [[ -z "${ENGINE}" ]]; then
  if command -v podman >/dev/null 2>&1; then
    ENGINE="podman"
  else
    ENGINE="docker"
  fi
fi

cmd="${1:-}"
shift || true

if [[ "${cmd}" == "" || "${cmd}" == "help" || "${cmd}" == "--help" || "${cmd}" == "-h" ]]; then
  cat <<'EOF'
Usage:
  ./run.sh build
  ./run.sh bash
  ./run.sh python <args...>
  ./run.sh handwrite <args...>

Env:
  ENGINE=podman|docker
  IMAGE_NAME=handwriting-synthesis:tf1
EOF
  exit 0
fi

if [[ "${cmd}" == "build" ]]; then
  "${ENGINE}" build -t "${IMAGE_NAME}" -f Containerfile .
  exit 0
fi

# Convenience alias to run the repo's CLI.
if [[ "${cmd}" == "handwrite" ]]; then
  cmd="python"
  set -- handwrite.py "$@"
fi

# Run container with repo bind-mounted so outputs land on your host.
USER_ARGS=()
# For Docker, mapping user avoids root-owned outputs. For Podman rootless this
# can break volume write permissions due to user namespaces, so we skip it.
if [[ "${ENGINE}" == "docker" ]] && command -v id >/dev/null 2>&1; then
  USER_ARGS=(--user "$(id -u):$(id -g)")
fi

exec "${ENGINE}" run --rm -it \
  "${USER_ARGS[@]}" \
  -v "$(pwd):/app:Z" \
  -w /app \
  "${IMAGE_NAME}" \
  "${cmd}" "$@"


