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
    parser.add_argument("--mode", choices=("basic", "profiles", "bindings", "native", "refill"), default="basic")
    args = parser.parse_args()
    files = list(args.directory.rglob("clients/Tester/report.json"))
    require(len(files) == 1, "Point at the output of exactly one multiplayer run")
    client = files[0].parent
    report = read(files[0])
    require(report["ok"] and not report["errors"] and report["steps_passed"] == report["steps_total"],
            "The fleet scenario did not finish successfully")
    require(report["trap_count"] == 0, "Fleet reported a client trap")
    joins = {"basic": 3, "refill": 1}.get(args.mode, 2)
    require(report["joins"] == joins and report["exit_codes"] == [0] * joins, "Missing clean sessions")
    server = client.parents[1] / "server"
    # Minecraft rotates latest.log at midnight, even during a scenario.
    # Require server assertions in the continuous process log. Scan both below.
    log = (server / "console.log").read_text(errors="replace")
    markers = {
        "basic": ["IT_BELT_OK", "IT_CHEST_OK", "IT_ONE_OK", "IT_RETURN_OK", "tick rate to 5.0", "tick rate to 20.0"],
        "bindings": ["IT_UNBOUND", "IT_TYPING", "IT_MODIFIED", "IT_CHOSEN", "IT_CONFLICT", "IT_PREVIOUS", "IT_CLASSIC",
                     "IT_RESTORED-CONFLICT", "IT_RESET", "IT_CLEARED", "IT_RETIRED", "IT_PERSISTED"],
        "native": ["IT_NATIVE-DEFAULT-CONFLICT", "IT_NATIVE-OLD", "IT_TYPING", "IT_MODIFIED", "IT_NATIVE-NEW",
                   "IT_NATIVE-PERSISTED", "IT_NATIVE-RESET"],
        "refill": ["IT_DIRT", "IT_BROKEN", "IT_FIVE", "IT_FOUR"],
    }
    for marker in markers.get(args.mode, []):
        require(marker in log, "Missing server verification of " + marker)
    traps = re.compile(r'TRAP_|SVC_ERR|CMD_EXEC_FAIL|"quarantined":\s*true|QUARANTINE MOD|BMOD_\w*FAIL')
    for side in (server, client):
        for prefix in ("console", "latest"):
            paths = list(side.glob(prefix + "*.log"))
            require(paths, f"Missing {side.name} {prefix} logs")
            if side == client and joins > 1:
                for n in range(1, joins + 1):
                    require(client / f"{prefix}-session{n}.log" in paths, f"Missing {prefix} for session {n}")
            for path in paths:
                require(not traps.search(path.read_text(errors="replace")), f"Inspect {path} for runtime errors")
    active = set()
    for snapshot in client.glob("*.json"):
        if snapshot == files[0]:
            continue
        data = read(snapshot)
        if "active_mods" not in data:
            continue
        active.add(data["active_mods"])
        for counter in ("trap_count", "failed_mods", "quarantined_count", "dropped_commands"):
            require(data[counter] == 0, f"{counter} at {snapshot.name}")
    require(active == {1} or (args.mode == "basic" and active == {3}),
            f"Unexpected client mod counts across snapshots: {active}")
    if args.mode in ("bindings", "native"):
        chat = read(client / "chat.json")["client"]
        require(chat["dropped_text_input_chars"] == 0 and chat["text_input_active"]
                and chat["screen_class"].endswith(".ChatScreen"),
                "The chat test missed the text field")
        search = read(client / "recipe-search.json")["client"]
        # SDK MENU_SCREEN_FLAG_RECIPE_BOOK_OPEN and MENU_SCREEN_FLAG_TEXT_FOCUSED.
        expected = (1 << 12) | (1 << 17)
        require(search["dropped_text_input_chars"] == 0 and search["text_input_active"]
                and search["menu"]["flags"] & expected == expected,
                "The inventory test missed the focused recipe search field")
    if args.mode == "profiles":
        for label, slot in (("first", 17), ("second", 35), ("cycle", 17), ("reloaded", 35)):
            menu = read(client / (label + ".json"))["client"]["menu"]
            require(menu["slots"][slot]["item"] == "minecraft:apple" and menu["carried"]["count"] == 0,
                    "Bad profile result at " + label)
    if args.mode != "basic":
        print(f"Verified {args.mode} with {joins} clean session(s).")
        return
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
