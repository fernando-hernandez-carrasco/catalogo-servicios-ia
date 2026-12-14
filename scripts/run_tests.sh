#!/usr/bin/env bash
set -euo pipefail

raiz="$(cd "$(dirname "$0")/.." && pwd)"
cd "$raiz"

python="$raiz/.venv/bin/python"
if [[ ! -x "$python" ]]; then
  echo "No está el entorno virtual en $python" >&2
  exit 1
fi

"$python" -m pytest -m unit
"$python" -m pytest -m integration
"$python" -m pytest -m e2e --headed --browser-channel chrome
