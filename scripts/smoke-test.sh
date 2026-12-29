#!/usr/bin/env bash

set -euo pipefail

IMAGE="${1:-agent-from-scratch:0.1.0-multistage}"

echo "Running smoke tests against $IMAGE"

docker run --rm --pull=never --network none \
    -e OPENAI_API_KEY=dummy-test-key \
    -i "$IMAGE" sh -eu <<'CHECKS'

check() {
    label=$1
    shift

    if "$@"; then
        echo "PASS: $label"
    else
        echo "FAIL: $label" >&2
        exit 1
    fi
}

check "Runtime user is appuser" test "$(whoami)" = appuser
check "Virtual environment exists" test -d /app/.venv
check "Application is executable" test -x /app/.venv/bin/agent-from-scratch
check "Source directory excluded" test ! -e /app/src
check "Python version is 3.13" \
    python -c 'import sys; sys.exit(sys.version_info[:2] != (3, 13))'
check "Runtime dependencies are available" \
    python -c 'import openai, pydantic, pydantic_settings'
check "Calculator addition works" \
    python -c 'import sys; from agent_from_scratch.tools import calculate; sys.exit(calculate("add", 2, 3) != 5)'
check "Development dependencies are excluded" \
    python -c 'import sys, importlib.util; sys.exit(any(importlib.util.find_spec(p) is not None for p in ("pytest", "ruff")))'
check "Application initializes successfully" \
    python -c 'from agent_from_scratch.main import main'

CHECKS

echo "All smoke tests passed!"