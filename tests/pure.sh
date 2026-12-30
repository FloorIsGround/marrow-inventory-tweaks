#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
stage="$(mktemp -d)"
trap 'rm -rf -- "$stage"' EXIT
cd "$stage"
printf 'Package { name: "inventory_tweaks", caps: [] }\n' > package.blood
cp "$root"/mod/core_*.blood "$root"/tests/core_*_tests.blood .
blood check
blood lint
blood test --engine vm
blood test --engine native
# --seeds selects the property tests only. Always run ordinary tests first.
blood test --engine native --seeds "${SEEDS:-1024}"
