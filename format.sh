#!/bin/bash
set -xe
FILESPEC=(jobrunner test-docker.py)
uv run --locked ruff format "${FILESPEC[@]}"
uv run --locked ruff check --fix "${FILESPEC[@]}"
