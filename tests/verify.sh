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
if marrow check mod --strict-wiring --sandbox --blood --db "$stage/deny" >"$stage/deny.log" 2>&1; then
    echo "Sandbox accepted inventory writes without permission" >&2
    exit 1
fi
grep -F '[.MenuWrite] is denied' "$stage/deny.log"
marrow check mod --strict-wiring --sandbox --allow-input-write --blood --db "$stage/check"
marrow build mod --release --db "$stage/build" -o "$stage/inventory-tweaks.bmod"
marrow fuse --compile mod --release --mc 26.4.1 --sandbox --allow-input-write \
    --check-sides --db "$stage/fuse" -o "$stage/pack.clot"
marrow inspect "$stage/pack.clot" --assets

# The portable build must remain eligible for client retention. The alternate
# build preserves the original mapping without changing the installed source.
python3 tools/native_controls.py "$stage/native"
marrow check "$stage/native" --strict-wiring --sandbox --allow-input-write --blood --db "$stage/native-check"
marrow fuse --compile "$stage/native" --release --mc 26.4.1 --sandbox --allow-input-write \
    --check-sides --db "$stage/native-fuse" -o "$stage/native.clot"
python3 tests/check_packs.py "$stage/pack.clot" "$stage/native.clot"
cmp mod/LICENSE "$stage/native/LICENSE"
cmp mod/LICENSE-UPSTREAM "$stage/native/LICENSE-UPSTREAM"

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
cp tests/{adapter_tests,binding_tests,native_binding_tests}.blood "$stage/native/"
marrow test "$stage/native" --db "$stage/native-tests" --engine native -k 'native controls require'
python3 tests/multiplayer.py >/dev/null
python3 tests/multiplayer.py --peers >/dev/null
python3 tests/multiplayer.py --profiles >/dev/null
python3 tests/multiplayer.py --refill >/dev/null
python3 tests/multiplayer.py --bindings >/dev/null
python3 tests/multiplayer.py --native >/dev/null
