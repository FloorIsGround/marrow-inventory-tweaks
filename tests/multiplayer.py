#!/usr/bin/env python3
"""Emit a marrow-fleet client scenario for a fresh disposable multiplayer world."""

import argparse
import json
import sys

MENU = "client.menu"
STEPS = []


def step(kind, **args):
    STEPS.append({"type": kind, **args})


def server(command, marker=None, wait=180):
    args = {} if marker is None else {"expect_log": marker, "timeout_ms": 5000}
    step("server_cmd", text=command, wait_ms=wait, **args)


def wait(ms=400):
    step("wait", ms=ms)


def key(code, action="tap"):
    step("key", key=code, action=action)


def check(path, expected):
    step("assert_state", path=path, equals=expected, timeout_ms=5000)


def save(label):
    step("state", save_as=label + ".json")
    step("screenshot", file=label + ".png")


def open_chest():
    step("click", x=480, y=300, button="right")
    check(MENU + ".slot_count", 63)
    wait()


def close():
    key("escape")
    wait(550)


def reconnect():
    step("disconnect")
    wait(650)
    step("reconnect")
    wait(1800)


def click(slot, button="left"):
    step("click_menu_slot", slot=slot, button=button)


def count(slot, expected):
    check(f"{MENU}.slots.{slot}.count", expected)


def cursor(expected):
    check(MENU + ".carried.count", expected)


def setup():
    server("difficulty peaceful")
    server("tp Tester 0.5 65 0.5 0 20", wait=700)
    server("fill -6 63 -6 6 63 6 stone")
    server("fill -6 64 -6 6 67 6 air")
    server("tp Tester 0.5 64 0.5 0 20")
    server("gamemode survival Tester")
    server("setblock 0 64 3 chest[facing=north]")
    for slot, item in [("hotbar.0", "dirt 2"), ("inventory.9", "dirt 10"),
                       ("inventory.21", "iron_pickaxe"), ("inventory.0", "apple 6")]:
        server(f"item replace entity Tester {slot} with minecraft:{item}")
    for slot, item in [(5, "dirt 31"), (10, "stone 32"), (11, "iron_ingot 7"), (13, "stone 27")]:
        server(f"item replace block 0 64 3 container.{slot} with minecraft:{item}")
    wait(700)


def remote_sort(peers):
    setup()
    check("client.gui_size", [480, 300])
    check("active_mods", 3 if peers else 1)
    server("tick rate 5", wait=500)
    key("r")
    wait(1700)
    key("e")
    check(MENU + ".slot_count", 46)
    count(36, 12)
    check(MENU + ".slots.9.item", "minecraft:iron_pickaxe")
    cursor(0)
    server('execute if data entity Tester Inventory[{Slot:0b,id:"minecraft:dirt",count:12}] '
           'run say IT_BELT_OK', "IT_BELT_OK")
    save("hotbar")
    close()
    open_chest()
    click(10, "middle")
    wait(1900)
    count(0, 59)
    cursor(0)
    server('execute if data block 0 64 3 Items[{Slot:0b,id:"minecraft:stone",count:59}] '
           'run say IT_CHEST_OK', "IT_CHEST_OK")
    save("chest")
    server("tick rate 20", wait=650)
    key("left_ctrl", "down")
    wait(130)
    click(0)
    wait(220)
    key("left_ctrl", "up")
    count(0, 58)
    count(29, 1)
    cursor(0)
    server('execute if data entity Tester Inventory[{Slot:11b,id:"minecraft:stone",count:1}] '
           'if data block 0 64 3 Items[{Slot:0b,id:"minecraft:stone",count:58}] '
           'run say IT_ONE_OK', "IT_ONE_OK")
    click(1)
    cursor(31)
    key("r")
    wait()
    # With ClientSort this button sits outside the panel. Never throw the cursor stack.
    step("click", space="gui", x=316, y=59 if peers else 76, button="left")
    wait()
    cursor(31)
    count(1, 0)
    save("carried")
    click(1)
    cursor(0)
    count(1, 31)
    close()
    reconnect()
    open_chest()
    count(0, 58)
    count(1, 31)
    count(29, 1)
    cursor(0)
    save("rejoined")
    close()


def cancel():
    # One destination forces each successive transfer to require a new client snapshot.
    # Interrupt the sequence in progress, then reconnect during a second transfer.
    for i in range(27):
        server(f"item replace block 0 64 3 container.{i} with minecraft:coal 1", wait=80)
    wait(550)
    open_chest()
    save("initial")
    key("space", "down")
    wait(130)
    click(0)
    wait(170)
    key("space", "up")
    close()
    open_chest()
    cursor(0)
    save("cancelled")
    wait(1300)
    save("stable")
    key("space", "down")
    wait(120)
    click(26)
    wait(110)
    key("space", "up")
    reconnect()
    open_chest()
    cursor(0)
    save("interrupted")
    wait(1050)
    save("settled")
    close()
    server("data get entity Tester Inventory")
    server("data get block 0 64 3 Items")


def tap(code):
    key(code)
    wait(280)


def point(x, y):
    step("mouse_move", x=2*x, y=2*y)
    wait(160)


def hit(x, y):
    point(x, y)
    step("click", space="gui", x=x, y=y, button="left")
    wait(240)


def chord(modifier, code):
    key(modifier, "down")
    wait(100)
    tap(code)
    key(modifier, "up")
    wait(100)


def edit(text):
    hit(27, 40)
    chord("left_ctrl", "a")
    for index, line in enumerate(text.splitlines()):
        if index:
            tap("enter")
        step("type_text", text=line)
        wait(130)
    hit(425, 284)


def profiles():
    setup()
    server("item replace entity Tester inventory.3 with minecraft:coal 5")
    server("item replace entity Tester inventory.7 with minecraft:torch 23")
    wait(800)
    tap("e")
    check(MENU + ".slot_count", 46)
    hit(317, 77)
    hit(240, 180)
    edit('<stuff>\n<camp>\n<fruit id="apple"/>\n<light id="torch"/>\n</camp>\n</stuff>')
    hit(240, 156)
    edit("Outside:\nD LOCKED\nA4 FROZEN\nA9 camp\nD1 pickaxe\n"
         "Inside:\nD LOCKED\nA4 FROZEN\nC9 camp\nC8 torch")
    hit(240, 228)
    point(22, 20)
    for action in ("first", "second", "cycle", "reloaded"):
        if action == "first":
            tap("r")
        elif action == "cycle":
            key("r", "down")
            wait(1320)
            key("r", "up")
        else:
            if action == "reloaded":
                close()
                reconnect()
                tap("e")
                check(MENU + ".slot_count", 46)
                point(22, 20)
            chord("2", "r")
        wait(950)
        save(action)
        cell = 17 if action in ("first", "cycle") else 35
        check(f"{MENU}.slots.{cell}.item", "minecraft:apple")
        if cell == 35:
            check(MENU + ".slots.34.item", "minecraft:torch")
        check(MENU + ".slots.12.item", "minecraft:coal")
        check(MENU + ".slots.36.item", "minecraft:iron_pickaxe")
        cursor(0)
    close()


def supply(damage=None):
    server("clear Tester")
    server("setblock 0 64 2 air")
    server("setblock 0 64 3 stone")
    if damage is None:
        items = ["dirt 1", "dirt 30", "dirt 19", "dirt 55"]
    else:
        items = [f"iron_pickaxe[minecraft:damage={n}]" for n in (damage, 15, 147)] + ["diamond_pickaxe"]
    for slot, item in zip(("hotbar.0", "inventory.0", "inventory.1", "inventory.2"), items):
        server(f"item replace entity Tester {slot} with minecraft:{item}")
    wait(820)


def bag(label, amount):
    tap("e")
    check(MENU + ".slot_count", 46)
    save(label)
    count(36, amount)
    cursor(0)
    close()


def mine(label, expected):
    step("click", x=480, y=300, button="left", action="down")
    wait(690)
    step("click", x=480, y=300, button="left", action="up")
    wait(760)
    bag(label, 1)
    server("data get entity Tester SelectedItem")
    marker = "IT_" + label.upper()
    server('execute if data entity Tester Inventory[{Slot:0b,id:"minecraft:iron_pickaxe",'
           'components:{"minecraft:damage":' + str(expected) + '}}] run say ' + marker, marker)


def refill():
    setup()
    supply()
    step("click", x=480, y=300, button="right")
    wait(1100)
    bag("placed", 19)
    server('execute if data entity Tester Inventory[{Slot:0b,id:"minecraft:dirt",count:19}] '
           'run say IT_DIRT', "IT_DIRT")
    supply(249)
    mine("broken", 147)
    for button, label in (("q", "drop"), ("f", "offhand")):
        supply()
        tap(button)
        wait(690)
        bag(label, 0)
    supply(244)
    tap("e")
    check(MENU + ".slot_count", 46)
    hit(317, 77)
    hit(160, 60)
    hit(240, 228)
    close()
    wait()
    mine("five", 245)
    server("setblock 0 64 3 stone")
    wait(480)
    mine("four", 147)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--peers", action="store_true", help="Expect ClientSort and Mouse Tweaks as well")
    modes.add_argument("--profiles", action="store_true", help="Exercise the editors, slots and profile persistence")
    modes.add_argument("--refill", action="store_true", help="Verify actual placement and tool damage on the server")
    args = parser.parse_args()
    if args.profiles:
        profiles()
    elif args.refill:
        refill()
    else:
        remote_sort(args.peers)
        cancel()
    for counter in ("trap_count", "quarantined_count", "dropped_commands"):
        check(counter, 0)
    mode = next((key for key, enabled in vars(args).items() if enabled), "basic")
    json.dump({
        "name": "inventory-tweaks-" + mode,
        "steps": STEPS,
        "forbid_logs": ["TRAP_", "SVC_ERR_DENIED", "CMD_EXEC_FAIL", '"quarantined":true', "QUARANTINE MOD"],
    }, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
