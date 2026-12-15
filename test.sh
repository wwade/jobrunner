#!/bin/bash
cd "$(dirname "$0")" || exit 1
set -xeuo pipefail

if [[ "${1:-}" == "--smoke" ]]; then
    shift
    uv sync --locked --no-dev --no-editable "$@"
    uv run --no-sync --no-dev bash -eu <<'SMOKE'
smoke_dir=$(mktemp -d)
trap 'rm -rf "$smoke_dir"' EXIT
cd "$smoke_dir"
export JOBRUNNER_STATE_DIR="$PWD/state"
job --rc-file /dev/null --foreground -- sh -c 'echo jobrunner-smoke > canary'
test "$(cat canary)" = jobrunner-smoke
test "$(job --rc-file /dev/null --count)" = 1
chatmail --help >/dev/null
SMOKE
    exit
fi

uv sync --locked "$@"
uv run --no-sync make
