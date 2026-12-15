#!/bin/bash
set -xeuo pipefail
useradd --no-create-home --uid "$_NEW_UID" me
su -c bash me << 'EOF'
   set -xeuo pipefail
   tools_dir=$(mktemp -d)
   python -m venv "$tools_dir"
   if [[ -n "${UV_DEFAULT_INDEX:-}" ]]; then
       export PIP_INDEX_URL="$UV_DEFAULT_INDEX"
   fi
   "$tools_dir/bin/python" -m pip install uv
   export PATH="$tools_dir/bin:$PATH"
   export UV_PROJECT_ENVIRONMENT="$HOME/.venv"
   export UV_PYTHON=/usr/local/bin/python
   if python -c 'import sys; sys.exit(sys.version_info[:2] != (3, 9))'; then
       /src/test.sh --smoke
   else
       /src/test.sh
   fi
EOF
