#!/usr/bin/env bash
# Exercise exactly the source package that would be installed, then stage
# tests and the SDK lint workspace separately. All outputs are disposable.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${MARROW_SDK:?Set MARROW_SDK to the matching Marrow SDK directory}"
[[ -f "$MARROW_SDK/workspace.blood" ]]
stage="$(mktemp -d)"
trap 'rm -rf -- "$stage"' EXIT
marrow --version
blood --version
marrow check mod --strict-wiring --sandbox --allow-input-write --blood --db "$stage/check"
marrow build mod --release --db "$stage/build" -o "$stage/inventory-tweaks.bmod"
marrow fuse --compile mod --release --mc 26.4.1 --sandbox --allow-input-write \
    --check-sides --db "$stage/fuse" -o "$stage/pack.clot"
marrow inspect "$stage/pack.clot" --assets

# blood lint needs the SDK workspace. Adjust only the paths in a temporary copy.
mkdir "$stage/lint"
cp -R "$MARROW_SDK"/. "$stage/lint/"
cp -R mod "$stage/lint/"
(
    cd "$stage/lint"
    sed -i '/^    members: \[/a\        "mod",' workspace.blood
    sed -i 's|"marrow.blood"|"mod/marrow.blood"|' mod/package.blood
    blood lint inventory_tweaks --db "$stage/lint-db"
)

tests/pure.sh
tests/host.sh
python3 tests/multiplayer.py >/dev/null
python3 tests/multiplayer.py --peers >/dev/null
python3 tests/multiplayer.py --profiles >/dev/null
python3 tests/multiplayer.py --refill >/dev/null
