# Reference and verification

## What was measured

The reference was [Inventory Tweaks 1.63](https://www.curseforge.com/minecraft/mc-mods/inventory-tweaks/files/2482481), CurseForge project 223094, file 2482481. It identified itself as `1.63+release.109.220f184`. The SHA-256 of the reference file was

```text
ef2fdcb59f9a766ee5c3c4c514c78f0a9e35b3d6bf02c17051b7dd4e94efdf7a
```

The comparison used an isolated Minecraft 1.12.2 client, Forge 14.23.5.2860, a fresh game directory, an offline test player and a disposable world. The evidence came from running the mod, its generated settings, visible slots, controls, screenshots and the [public guide](https://inventory-tweaks.readthedocs.io/en/latest/). The guide predates 1.63. The original implementation was not read, extracted or decompiled. The [MIT notice from the pinned revision](https://github.com/Inventory-Tweaks/inventory-tweaks/blob/220f184e98d4d938a3edc9e3e244f702032ef15f/LICENSE.md) is preserved verbatim.

The fixtures below give reproducible examples. Coverage is limited to the sampled behaviors.

| Fixture | Observed result and port check |
| --- | --- |
| Default player sort | The generated rule was `D LOCKED`. A matching bag stack topped up an occupied hotbar cell. Empty hotbar cells stayed empty. R targeted the player even at a chest. |
| Tools | In the sampled set, an iron sword preceded a diamond sword. Diamond picks preceded iron picks, with the less damaged pick first. |
| Profiles and tree | A custom group could select items for a specific cell. Frozen cells stayed put during a sort. Number plus R selected a named rule set. Holding R cycled sets. |
| Chest controls | Three sort controls appeared beside settings. Repeated middle clicks cycled default, columns and rows. A sparse seven-type row layout used columns 1, 4 and 7. |
| Modified clicks | Ctrl moved one item, Ctrl+Shift moved matching stacks, Space moved the source section and number 5 selected the fifth hotbar cell. A right-click transfer could skip a merge. |
| Portable crafting | A middle click compacted 11 and 1 identical planks to 12 in the input grid. R moved ingredients back into the inventory. |
| Refill | Placing the last dirt chose 19 from stacks of 30, 19 and 55. Breaking an iron pick chose damage 147 over damage 15 and a diamond pick. A diamond pick alone did not replace iron. |
| Repair-friendly | The held iron pick stayed at damage 245, with five uses remaining. At 246, the spare with damage 147 took its place. |
| Pickup | A new stack could enter an empty matching cell. Without a vacancy there it could move into a bag gap. |

For a repeatable chest comparison, put **166 stone**, **192 cobblestone**, **12 dirt**, **128 coal**, **16 iron ingots** and **11 apples** into a three-row chest, split across legal stacks. The following are zero-based storage indices, with 0 at the top left. The same examples are exercised in [core_plan_tests.blood](../tests/core_plan_tests.blood).

| Item | Default | Columns | Rows |
| --- | --- | --- | --- |
| Stone, 64 / 64 / 38 | 0, 1, 2 | 0, 9, 18 | 0, 1, 2 |
| Cobblestone, 64 / 64 / 64 | 3, 4, 5 | 1, 10, 19 | 4, 5, 6 |
| Dirt | 6 | 2 | 9 |
| Coal, 64 / 64 | 7, 8 | 3, 12 | 13, 14 |
| Iron ingots | 9 | 4 | 18 |
| Apples | 10 | 5 | 22 |

## Boundaries

* The item order and group vocabulary are authored for current registry IDs. Untested items use family, block, food and ID ordering. Crowded chest bands spill into unused cells. The exact fallback order, ties, lock conflicts and dense layouts can differ.
* [Rules and trees](RULES.md) use bounded native editors. There is no general XML loader or external file opener. Legacy numeric IDs, damage selectors, component-specific selectors and arbitrary shortcuts are outside the supported grammar.
* The original could replace already equipped armor during a sort. This port fills empty slots only and skips unknown, binding and special gear. It does not compare enchantment quality. It also protects frozen cells during refill, including a case where the reference refilled one.
* The original exposed Alt throwing, output crafting shortcuts and a server movement option. Those operations are intentionally omitted. Vanilla controls still apply. Only the main hand is watched for use, breakage and repair. Unwitnessed or delayed updates may be skipped.
* This is client-side automation. It cannot identify a server plugin that represents an action as an ordinary transferable chest stack. Avoid sorting shop menus and respect server rules. No multiplayer test proves behavior on every server or with every mod.

## Transaction checks

The adapter accepts a live survival or adventure player and a known menu layout. It checks slot groups, sections, indices, active and pickup flags, capacity, stack identity, the cursor and screen state. It rejects result, fake, ignored, destroy, creative, wrapped, bundle and noninteractive slots in the working grid. Each open-menu placement is checked with the live source, including the reverse direction for swaps and the return path for partial merges.

A plan contains at most 192 moves. A client callback dispatches at most three independent moves, using normal pickup, right-click placement, hotbar swap or an opt-in armor quick move. Each new batch requires the same world, dimension, screen generation and menu plus the predicted contents. Changes, new input, disconnection or an eight-second deadline stop remaining work. Already accepted clicks are not rolled back. A refused click stops the sequence instead of trying to recover an unknown cursor.

The client tick handles the sort key, active work and a selected-hand watch. There is no simulated server tick requirement. Whole-grid reads require an operation or a local pickup event. The HUD draws from screen metadata. Registry names are cached by world and resolved as needed. No client state is claimed during dedicated initialization, reload or shutdown.

## Build and automated checks

Use Linux, Bash, GNU sed, Python 3, Blood 0.0.26, the matching Blood C compiler driver and the SDK bundled with Marrow 0.3.25 or 0.3.26. Put the intended tools on PATH and set `MARROW_SDK` and `BLOOD_CC`. From the repository root run

```sh
SEEDS=16384 tests/verify.sh
```

The script builds in temporary directories and does not edit the installed SDK. It checks strict wiring, sandbox permissions, release build, side-checked release fuse, both controls variants and lint. It runs 19 pure tests on the VM and native engine, then three native properties at the requested seed count. The default is 1,024 per property. These include an independent cursor-and-click interpreter and repeat-sort stability checks. Four pure adapter guards run on the VM. All ten portable adapter tests, including SimHost, run natively. A separate native test uses the staged Controls variant and checks the physical press, modifier and focus guards.

SimHost cases exercise stale mirrors, timeout, disconnect, screen replacement, nonempty cursor, exact placement denial, changed contents, ghost slots, different capacities and mixed-pack lifecycle callbacks. The key checks cover an absent catalog, a second page of controls, keyboard and mouse code spaces, live conflicts, failed resets, focus, modifiers, text fields and interrupted presses. Both Marrow versions passed the build and test sequence with 16,384 seeds per property.

## Game checks

Use a configured `marrow-fleet` with Minecraft 26.4.1. These scenarios issue commands, change blocks, adjust tick rate and replace or clear **Tester** inventory. Run them only in fresh, isolated fleet worlds. They do not require a player account. Set `FLEET_HOST` to a configured worker with the requested runtime. Use a fresh, empty output directory per run.

```sh
mkdir -p build
python3 tests/multiplayer.py >build/basic.json
marrow-fleet run --hosts "$FLEET_HOST" --schedule queue --marrow-runtime 0.3.26 --kind multiplayer --timeout 420 \
    --client-mod mod --vanilla-server --mp-width 960 --mp-height 600 \
    --client Tester=build/basic.json --out-dir build/basic
python3 tests/check_multiplayer.py build/basic
```

The checker expects exactly one job. The basic test selects K through the inventory settings, slows the server to 5 TPS and verifies the hotbar and chest on the server, restores 20 TPS, transfers exactly one stone, protects a carried stack and verifies another player sort after reconnect. It then interrupts a 27-stack transfer by closing the menu and a second one by disconnecting. The checker compares all item totals and stable snapshots after both interruptions. It also checks raw console and game logs across the joins. It fails if timing misses either interruption window.

For additional vanilla-server runs, generate a scenario with `--profiles`, `--refill` or `--bindings`. Substitute its path and output directory in the fleet command and give the checker the corresponding `--mode profiles`, `--mode refill` or `--mode bindings` option. See [the compatibility checks](COMPATIBILITY.md) for the separate server pack and the optional native build.

* **Profiles** enters a nested item tree and two profiles in the native editors. Apples move between A9 and C9, the pick stays in D1 and coal stays frozen at A4. This tests a custom J binding, the number chord, a held key and persisted settings after reconnect.
* **Refill** places the last dirt, breaks a pick and tests drop and offhand swap exclusions. It enables repair-friendly refill in settings and checks the selected tool on the server at five and four remaining uses.

For coexistence, stage one disposable pack with this mod and the unmodified release sources of [ClientSort v0.0.2](https://github.com/MarrowMC/clientsort/tree/9b2f50f974764fe2ad8bdf218a43e294fa1b8d9a) and [Mouse Tweaks v0.0.2](https://github.com/MarrowMC/mousetweaks/tree/58adabf54f8ec9c93d334c7fa8853b48dec75939). Each mod needs its own directory with a root `marrow.blood`. Use one pack argument so the three mods run together.

```sh
python3 tests/multiplayer.py --peers >build/peers.json
marrow-fleet run --hosts "$FLEET_HOST" --schedule queue --marrow-runtime 0.3.26 --kind multiplayer --timeout 420 \
    --mod build/pack --mp-width 960 --mp-height 600 \
    --client Tester=build/peers.json --out-dir build/peers
python3 tests/check_multiplayer.py build/peers
marrow-fleet run --hosts "$FLEET_HOST" --schedule queue --marrow-runtime 0.3.26 --kind server --timeout 420 \
    --mod build/pack --server-cmd reload --server-cmd "save-all flush" \
    --stage1-expect-log "Reloading!" --stage1-expect-log "Saved the game" \
    --restart --restart-cmd list --restart-expect-log "players online" \
    --forbid-log TRAP_ --forbid-log SVC_ERR --forbid-log CMD_EXEC_FAIL \
    --out-dir build/restart
```

## 0.1.1 compatibility results on Minecraft 26.4.1

These checks used Marrow 0.3.26 on the client. The separate server pack contained only Crops Love Rain 0.1.1. The vanilla server ran without Marrow.

| Client and server | Observations |
| --- | --- |
| Published 0.1.0 client, separate server pack | The client reported zero active mods after joining and again after reconnecting. R left the two dirt stacks separate. |
| Portable client, separate server pack | One client mod remained active across two reconnects. The server confirmed a second player sort after reconnecting. The binding and profile scenarios also passed. |
| Portable client, vanilla server | The 197-step basic, 473-step binding and 199-step profile scenarios passed. These included a failed reset, chat input and a focused recipe search. |
| Optional native client, vanilla server | The 240-step test changed the original Controls row to K and confirmed it on reconnect. The conflicting R default, Ctrl+K and key presses in chat left the stacks unchanged. Reset restored the conflict. |

The binding checks changed the key in Controls on a fresh disposable client. A separate test supplied a configuration with an existing item group, a rule for cell A9, disabled auto-refill and disabled middle-click sorting. The portable key started off. After the tester chose J and reconnected, both options remained off and the server confirmed six apples in A9. The portable build cannot import an absent native binding. [Upgrade instructions and pack boundaries](COMPATIBILITY.md) describe the two builds.

## Original 0.1.0 results on Minecraft 26.4.1

| Check | Result |
| --- | --- |
| Vanilla server, Marrow 0.3.25 client | 155 steps, three joins, both interruptions conserved all 27 coal. |
| Vanilla server, Marrow 0.3.26 client | Same 155 steps, three joins and item totals. |
| Editor and profile scenario, 0.3.25 | 191 steps, including a second join with saved settings. |
| Main-hand refill scenario, 0.3.25 | 160 steps. The server confirmed 19 dirt and pick damage 147, 245 and 147. |
| Both peers, 0.3.25 | The same transfer, carried-stack and interruption checks passed with both peers on the client and server. |
| Both peers, dedicated server | Reload, save, stop and a second server process succeeded with each SDK version. |

The captured client and server consoles and game logs were checked for traps, denied service calls, command failures and quarantine. Offline clients also logged authentication and window-icon warnings from the game.

In-game checks also covered a standalone integrated client, each peer independently, both peers together, editor validation and discard, crafting inputs, modifier clicks, pickup routing and empty armor slots. Screen checks used 480×300 and 320×240 logical pixels at scale 2, including long chest titles, a six-row chest and the recipe book. The native title may extend beyond its own panel. The controls move aside. With a narrow overlaid recipe book, the settings button hides until the book closes.

The public gallery contains selected gameplay captures. The test worlds, private evidence, reference files, peer sources, binaries and logs are excluded.
