# Inventory Tweaks for Marrow

An unofficial Blood implementation of [Inventory Tweaks 1.63](https://www.curseforge.com/minecraft/mc-mods/inventory-tweaks/files/2482481) for Minecraft **26.4.1**. In the 0.1.1 source, open **…** in your inventory and choose **Use K** or set another free letter. Press it to sort. With the default rules, a stack of 2 dirt on the hotbar and another 10 in the bag become 12 in the same hotbar slot.

The client mod is in [mod/](mod/). Its ID is `inventory-tweaks`. It was tested with **Blood 0.0.26** on **Marrow 0.3.25** and **0.3.26**. The server can be vanilla. Check the server's rules before using inventory automation.

<!-- release-gallery -->
![Default sorting merges the two stone stacks into 59 stone and the carrots into 21.](docs/media/organized.png)

[Download 0.1.1](https://github.com/FloorIsGround/marrow-inventory-tweaks/releases/tag/v0.1.1) · Client only · [Release checks](release/README.md)

<details>
<summary>More gameplay screenshots</summary>

![The same chest before sorting, with tools, food and resources spread over three rows.](docs/media/scattered.png)

The same chest before sorting, with tools, food and resources spread over three rows.

![The chest header offers default, column and row sorting beside the settings button.](docs/media/sort-button.png)

The chest header offers default, column and row sorting beside the settings button.

![Choosing Use K sets the sort shortcut without moving any items.](docs/media/chosen-key.png)

Choosing Use K sets the sort shortcut without moving any items.

![Keyboard sorting starts off so it cannot compete with an existing Minecraft key.](docs/media/sort-options.png)

Keyboard sorting starts off so it cannot compete with an existing Minecraft key.

![After pressing K, the first hotbar slot contains all 12 dirt and the pickaxe is in the first bag slot.](docs/media/hotbar.png)

After pressing K, the first hotbar slot contains all 12 dirt and the pickaxe is in the first bag slot.

</details>

<!-- /release-gallery -->

## Controls

The portable build starts with keyboard sorting off. Select **… → Sort key** and press a free letter. **Esc** cancels and **Backspace** clears the key. **Use K** and **Reset** select K if it is free. Mouse controls work without a sort key.

**Upgrading from 0.1.0** — Note your previous key first. The portable build keeps your rules, profiles and preferences but cannot import an absent Minecraft Controls entry. Minecraft 26.4.1 assigns R to **Repeat Recipe/Trade** by default. A conflicting sort key stays inactive. See [upgrading and the optional native Controls build](docs/COMPATIBILITY.md).

| In survival or adventure | What happens |
| --- | --- |
| **Sort key** in the world, in your inventory or at a chest | Sort the player inventory. An open player crafting grid returns ingredients to available space first. |
| **Middle click** a player slot | Sort the player side. On one of the four crafting inputs, compact and sort just those inputs. |
| **Middle click** a chest slot | Sort storage. Repeat within a second to cycle through columns, rows and default. |
| **Z**, **II**, **=** in the chest header | Sort storage in default order, columns or rows. These are buttons. |
| **…** | Open settings, shortcut help and the rules and item tree editors. |
| **1–9** held with the **sort key**, or hold the **sort key** | Choose a profile or cycle once per second when multiple profiles exist. |
| **Ctrl** + click | Transfer one item across sections. |
| **Ctrl** + **Shift** + click | Transfer matching stacks from this section, keeping different components separate. |
| **Space** + click | Transfer everything that fits from this section. |
| **W** or **↑**, **S** or **↓** + click | Move one stack up or down between storage, bag and hotbar. |
| **1–9** + click | Move to a hotbar cell. Hold the number before pointing at the source. Vanilla can already swap on key press over a slot. |
| **Shift** + click | Vanilla quick move. **Shift** + right click targets a free slot when Mouse Tweaks is absent. |

Use right click with a transfer modifier to prefer an empty slot instead of merging. The hotbar number shortcut always names its destination. Other modifiers are fixed. Leave the cursor empty before starting a sort. Close the menu or click to stop remaining work.

## Settings

* **Auto-refill** is on by default. After using the last item, it chooses the smallest matching stack. After a tool breaks, it prefers the most worn spare of the same item. Repair-friendly refill is optional and switches a worn tool with fewer than five uses left when a suitable spare exists.
* **Sort on pickup** is off by default. A single identifiable new stack can move to an empty matching cell. Otherwise it can move from a locked hotbar into a free bag slot. Merged or ambiguous pickups are left alone.
* **Auto-equip armor** is off by default. Sorting in the open player inventory can fill empty armor slots with recognized gear. It never replaces worn armor.
* **Sound, shortcuts, middle click and chest buttons** start enabled. With [ClientSort](https://github.com/MarrowMC/clientsort) present, it owns middle click and the sort buttons. Look above or beside the panel for **…**. With [Mouse Tweaks](https://github.com/MarrowMC/mousetweaks) present, it keeps Shift drags, right drags and wheel input.

[Write rules and item groups](docs/RULES.md) to pin equipment, reserve a slot, arrange food or switch layouts. Settings use Marrow's client configuration. Edits stay in the editor until saved.

## Scope and safety

The supported menus are the survival inventory and standard nine-wide storage with one to six rows. The mod uses ordinary player clicks through Marrow's `MenuWrite`. It checks the menu, cursor, item identities, slot permissions and predicted contents before continuing. It sends no custom server packets, inventory writes, creative actions, drops or outside clicks. A correction can leave a sort partially complete. If a click is refused mid-transfer, check your cursor before starting again.

This is a partial port. The default ordering is reconstructed from observations and modern item IDs. Dense chest layouts, new items and component-sensitive rules can differ from Forge. There is no Alt throw, crafting-output shortcut, arbitrary container support or optional server acceleration. A bundle, filtered or unidentified slot can cause the operation to stop. See [reference measurements and differences](docs/VERIFICATION.md).

## Build

With the matching `marrow` and `blood` on PATH, `MARROW_SDK` set to that runtime's SDK directory and `BLOOD_CC` pointing at the Blood compiler driver, run

```sh
mkdir -p build
marrow check mod --strict-wiring --blood --sandbox --allow-input-write --db build/check
marrow fuse --compile mod -o build/inventory-tweaks.clot --mc 26.4.1 \
    --release --sandbox --allow-input-write --check-sides --db build/fuse
marrow inspect build/inventory-tweaks.clot --assets
```

Marrow uses the input-write sandbox option to grant `MenuWrite`. The mod requests `Input`, `Hud`, `WorldRead`, `MenuWrite` and `Save`. For a source pack include the contents of `mod/` as one mod. Keep the tests and docs outside the pack. Run `tests/verify.sh` for the clean build and automated checks.

## Credit and license

[Inventory Tweaks](https://www.curseforge.com/minecraft/mc-mods/inventory-tweaks) was created by Marwane Kalam-Alami (JimeoWan) and maintained by Kobata, with contributions from cpw, Fostenel, the translators, testers and other Inventory Tweaks contributors. The original project credits Evenprime's Convenient Inventory as inspiration. See the [original documentation](https://inventory-tweaks.readthedocs.io/en/latest/) and [original MIT notice](mod/LICENSE-UPSTREAM).

This independent, unofficial port by FloorIsGround is [MIT licensed](mod/LICENSE). It uses new Blood code and native UI primitives. No Forge implementation, logo, original distribution or game assets are included. Inventory Tweaks ReFoxed is a separate project.
