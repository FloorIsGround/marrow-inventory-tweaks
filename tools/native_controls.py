#!/usr/bin/env python3
"""Stage a separate source tree with the original Minecraft Controls row."""

import argparse
import shutil
from pathlib import Path


KEYBINDS = '''    keybinds: [
        Keybind { id: "inventory-tweaks:sort", category: "inventory-tweaks:main", default_key: 82, context: .Universal },
    ]
'''


def stage(output):
    here = Path(__file__).resolve().parent
    source = here.parent / "mod"
    if output.exists() or source in output.parents or here in output.parents:
        raise SystemExit("Choose a new output directory outside mod/ and tools/")
    manifest = (source / "marrow.blood").read_text(encoding="utf-8")
    marker = "    client_config:"
    if "keybinds:" in manifest or manifest.count(marker) != 1:
        raise SystemExit("Review the mod manifest before staging native controls")
    mode = "priv const NATIVE_CONTROLS: bool = false"
    bindings = (source / "bindings.blood").read_text(encoding="utf-8")
    if bindings.count(mode) != 1:
        raise SystemExit("Review the controls mode before staging native controls")
    output.mkdir(parents=True)
    for path in sorted(source.iterdir()):
        if path.suffix == ".blood" or path.name in ("LICENSE", "LICENSE-UPSTREAM"):
            shutil.copyfile(path, output / path.name)
    (output / "marrow.blood").write_text(manifest.replace(marker, KEYBINDS + marker), encoding="utf-8")
    (output / "bindings.blood").write_text(bindings.replace(mode, mode.replace("false", "true")), encoding="utf-8")
    labels = Path("assets/inventory-tweaks/lang/en_us.json")
    (output / labels).parent.mkdir(parents=True)
    shutil.copyfile(here / "native" / labels, output / labels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    stage(parser.parse_args().output.resolve())
