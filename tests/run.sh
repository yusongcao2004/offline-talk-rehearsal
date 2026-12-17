#!/bin/sh
set -eu

root=$(CDPATH= cd -P "$(dirname "$0")/.." && pwd -P)

"${PYTHON:-python3}" -B "$root/tests/check_cases.py"
if command -v node >/dev/null 2>&1 && node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 16 ? 1 : 0)'; then
    node "$root/tests/navigation.js"
else
    echo "SKIP: slide navigation needs Node.js 16 or newer"
fi
