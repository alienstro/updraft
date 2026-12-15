#!/usr/bin/env bash
# Sets up .venv in this folder. Writes nothing outside the repo except the pip cache.
set -euo pipefail

cd "$(dirname "$0")/.."

ok() { "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; }

PY=""
if [ -n "${PYTHON:-}" ]; then
  if command -v "$PYTHON" >/dev/null 2>&1 && ok "$PYTHON"; then
    PY="$PYTHON"
  fi
else
  for cand in python3 python3.13 python3.12 python3.11; do
    if command -v "$cand" >/dev/null 2>&1 && ok "$cand"; then
      PY="$cand"
      break
    fi
  done
fi

if [ -z "$PY" ]; then
  echo "Updraft needs Python 3.11 or newer, and none was found. Install it and run this again." >&2
  exit 1
fi

echo "Using $($PY --version) at $(command -v "$PY")"

if [ ! -x .venv/bin/python ]; then
  "$PY" -m venv .venv
fi

.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -e '.[dev]'

if [ "$(uname -s)" = "Darwin" ]; then
  .venv/bin/python -m pip install --quiet -e '.[mac]'
fi

touch .venv/.stamp

cat <<'MSG'

Done. Next commands:
  make demo      # dry run, needs no key and no network
  make doctor    # check this machine
  make test      # run the tests
MSG
