#!/usr/bin/env python3
"""Check a single run of multiplayer.py, including every reconnect's console."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path


def require(ok, what):
    if not ok:
        raise SystemExit(what)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sample(client, label):
    state = read(client / (label + ".json"))
    for key in ("trap_count", "quarantined_count", "dropped_commands"):
        require(state[key] == 0, f"{label} has nonzero {key}")
    menu = state["client"]["menu"]
    require(menu["slot_count"] == 63, f"{label} has an unexpected menu")
    require(menu["carried"]["count"] == 0, f"{label} has a nonempty cursor")
    slots = menu["slots"]
    require([v["index"] for v in slots] == list(range(63)), f"{label} has invalid indices")
    totals = Counter()
    contents = []
    moved = 0
    for slot in slots:
        item, n = slot["item"], slot["count"]
        require(0 <= n <= slot["max_stack"], f"{label} has invalid stack {slot['index']}")
        contents.append((item, n))
        if n:
            totals[item] += n
            if slot["index"] >= 27 and item == "minecraft:coal":
                moved += n
    expected = {"minecraft:coal": 27, "minecraft:stone": 1, "minecraft:apple": 6,
                "minecraft:dirt": 12, "minecraft:iron_pickaxe": 1}
    require(totals == expected, f"{label} has wrong totals {totals}")
    return contents, moved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="A fleet output directory for one scenario")
    args = parser.parse_args()
    files = list(args.directory.rglob("clients/Tester/report.json"))
    require(len(files) == 1, "Point at the output of exactly one multiplayer run")
    client = files[0].parent
    report = read(files[0])
    require(report["ok"] and not report["errors"] and report["steps_passed"] == report["steps_total"],
            "The fleet scenario did not finish successfully")
    require(report["joins"] == 3 and report["exit_codes"] == [0, 0, 0], "Missing clean reconnects")
    server = client.parents[1] / "server"
    log = (server / "latest.log").read_text(errors="replace")
    for marker in ("IT_BELT_OK", "IT_CHEST_OK", "IT_ONE_OK", "tick rate to 5.0", "tick rate to 20.0"):
        require(marker in log, "Missing server verification of " + marker)
    traps = re.compile(r'TRAP_|SVC_ERR|CMD_EXEC_FAIL|"quarantined":\s*true|QUARANTINE MOD|BMOD_\w*FAIL')
    for side in (server, client):
        for prefix in ("console", "latest"):
            paths = list(side.glob(prefix + "*.log"))
            require(paths, f"Missing {side.name} {prefix} logs")
            for path in paths:
                require(not traps.search(path.read_text(errors="replace")), f"Inspect {path} for runtime errors")
    initial, n = sample(client, "initial")
    first, a = sample(client, "cancelled")
    second, b = sample(client, "interrupted")
    require(n == 0 and 0 < a < b < 27, "One transfer missed the interruption window")
    require(first == sample(client, "stable")[0], "More moves after menu close")
    require(second == sample(client, "settled")[0], "More moves after reconnect")
    require(initial[27:30] == first[27:30] == second[27:30], "Unrelated player slots changed")
    print(f"All 27 coal accounted for. {a} moved before close, {b} total before reconnect.")


if __name__ == "__main__":
    main()
