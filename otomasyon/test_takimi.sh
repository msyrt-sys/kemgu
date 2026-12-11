#!/usr/bin/env bash
# Codex ve entegrasyon işlerinde isteğe bağlı x86 koşucusunu kullan.
set -euo pipefail

cd "$(dirname "$0")/.."
is=${KEMGU_TEST_IS:-10}
if [[ ! "$is" =~ ^[1-9][0-9]*$ ]]; then
    printf '%s\n' 'KEMGU_TEST_IS pozitif bir tam sayı olmalı.' >&2
    exit 2
fi
secenek=(-k "-j$is" --output-sync=target)
if [[ -v KOSUCU ]]; then
    exec make "${secenek[@]}" test_tumu_bolunmus "KOSUCU=${KOSUCU:-yerel}" "KOSUCU_YEREL_IS=$is"
fi
exec make "${secenek[@]}" test_tumu_olcum
