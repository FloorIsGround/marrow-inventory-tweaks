#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
stage="$(mktemp -d)"
trap 'rm -rf -- "$stage"' EXIT
cp -R "$root/mod" "$stage/inventory-tweaks"
cp "$root/tests/adapter_tests.blood" "$root/tests/binding_tests.blood" "$stage/inventory-tweaks/"
# SimHost requires the native engine. The pure layout and metadata guards
# are also exercised in the VM.
marrow test "$stage/inventory-tweaks" --db "$stage/db" --engine vm \
    -k 'classic header' -k 'every unsafe' -k 'open and closed' -k 'portable letters'
marrow test "$stage/inventory-tweaks" --db "$stage/db" --engine native
