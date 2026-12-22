#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
exec python3 -B -X utf8 tools/tohum/tohum.py dogrula "$@"
