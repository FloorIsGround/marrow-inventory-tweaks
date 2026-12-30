#!/usr/bin/env python3
"""Guard retention metadata and the opt-in native Controls ID."""

import json
import subprocess
import sys


def require(value, reason):
    if not value:
        raise SystemExit(reason)


def inspect(path):
    data = json.loads(subprocess.check_output(["marrow", "inspect", "--content", "--json", path]))
    require(data["ok"] and data["digest_ok"] and not data["class_patches"], "Unexpected pack structure")
    [mod] = data["mods"]
    require(mod["id"] == "inventory-tweaks" and mod["side"] == "client", "Client identity changed")
    require(set(mod["caps"].strip("[]").split(", ")) == {".Input", ".Hud", ".WorldRead", ".MenuWrite", ".Save"},
            "Unexpected capability change")
    return data


def main():
    portable, native = map(inspect, sys.argv[1:])
    require(portable["mods"] == native["mods"], "The controls variants must share hooks, ID and permissions")
    require(portable["mcnt"] == 0 and int(portable["required_pack_hash"], 16) == 0
            and portable["assets"] == 0, "Portable build gained required pack data")
    require(native["mcnt"] == 1 and int(native["required_pack_hash"], 16) != 0
            and native["assets"] == 1, "Unexpected native build contents")
    [row] = [entry for entry in native["content"]["tables"] if entry["count"]]
    require(row["name"] == "keybind" and row["ids"] == ["inventory-tweaks:sort"],
            "Previous Controls entry missing")
    print("Client-only portable pack and original native Controls ID verified.")


if __name__ == "__main__":
    main()
