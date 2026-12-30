# Multiplayer and sort keys in 0.1.1

## Upgrading

1. In 0.1.0, check **Options → Controls → Key Binds → Inventory Tweaks**. Record the binding or note that it is unbound. If you plan to switch back, keep a backup of your game options. Minecraft can discard settings for absent controls when it saves.
2. Close the game and replace the old client mod with **one** of the builds below. Keep the same game directory. The mod ID and the existing Marrow client configuration keys are unchanged.
3. In the portable build, open the survival inventory and select **…**. Select **Sort key** and press a free letter, or choose **Use K**. Leave it off to use only mouse controls. Choosing the key does not sort anything. Return to the game before pressing it to sort.
4. Check **… → ?** for the active binding. Test with an empty cursor. With the original default rules, two dirt in the first hotbar slot and ten in the bag should become twelve in that hotbar slot.

The original row is absent from the portable build. The read-only Marrow input catalog cannot distinguish a new player from one who changed or cleared an absent control. Keyboard sorting therefore starts off even on a new installation. The mod never edits Minecraft bindings or opens the options file. Marrow stores the separate choice under `sort_key` in the mod's client configuration. Before you make a choice, pressing a free K can show a one-time hint in the current session. It leaves your items and controls alone.

### Checking an existing configuration

In a disposable instance, put these settings in `config/inventory-tweaks.bcfg` before the first launch. The file intentionally has no `sort_key`.

```text
rules = A9 favorite
tree = favorite = apple
refill = false
sound = false
middle = false
shortcuts = true
buttons = true
```

With the portable build, confirm that the shortcut, auto-refill and middle click all start off. Choose J, then sort six apples into the rightmost cell of the first bag row. Move the apples away and reconnect. J should put them back in that cell. The two toggles should still be off. Use a different free letter if J is taken.

## Portable build

Install [mod/](../mod/) or follow the [build steps](../README.md#build). In settings, **Esc** cancels a pending key change. **Backspace** or **Delete** while choosing clears the shortcut. **Reset** tries K and keeps the existing selection if K is occupied.

* Use a single physical A–Z key. The labels use US key positions. W and S are reserved for transfers. Chords with Shift, Ctrl, Alt, Super or F3 do not trigger a portable sort. Number keys 1–9 still select profiles with the sort key.
* On Minecraft 26.4.1, **Repeat Recipe/Trade** normally owns R. If you want the classic R shortcut, first move or clear that action yourself in Controls. Other active bindings can also reserve R.
* A key already assigned to an unmodified keyboard action in the live Controls catalog is unavailable. This includes registered mod keys and some debug keys. A late conflict suspends sorting without changing the saved key. Choose another free key or resolve the conflict in Controls. The mod cannot discover actions implemented by other mods outside the Controls catalog.
* A press must begin in gameplay or a supported container, with the window focused and the cursor empty. Text input, changing screens, loss of focus and changes to the Controls catalog stop a held shortcut. The mod leaves normal typing to the active screen.

This client has no registered pack content, assets or required pack hash. Marrow can keep it active when a server offers a separate pack. Retention still depends on host policy and a free mod slot. A conflicting pack, denied permission or unsupported menu can prevent sorting. The mod never changes pack negotiation or installation consent. Inventory operations still require `MenuWrite` and obey the same slot and server checks as before.

**Package the portable client separately** if you join servers with other packs. Marrow checks the entire `.clot`. For example, fusing this client with ClientSort and Mouse Tweaks 0.0.2 produced a pack with a shared client/server module, six keybinds and a nonzero required hash. An empty Marrow server replaced that combined pack on join. Putting a portable mod inside it does not make the pack portable.

## Optional Minecraft Controls build

Use this build for the original settings row, including bindings outside the portable letter range. It preserves the `inventory-tweaks:sort` ID, category, English labels and R default. It follows the current native mapping, including an unbind. A conflict in Controls disables the sort, so a fresh client may need to choose a different key immediately. Reset in Minecraft restores the original R default, which can conflict again.

```sh
python3 tools/native_controls.py build/native-source
marrow fuse --compile build/native-source -o build/native.clot --mc 26.4.1 \
    --release --sandbox --allow-input-write --check-sides --db build/native-db
marrow inspect --content build/native.clot
```

Choose a new staging directory. The source tree includes both licenses. Both variants use the same mod ID and cannot be installed together. The native build ignores the portable binding and leaves it saved. Its native keybind is required pack content. Choose a free keyboard key for reliable use across menus. Standard inventory clicks take priority over mouse bindings in a container. Use it with vanilla servers or a matching Marrow pack. A different Marrow server pack can unload it.

## Reproducing the checks

Use a disposable, English-language 26.4.1 fleet client at GUI scale 2 with fresh options. The binding tests click the actual Controls screen and change keys **inside that disposable game directory**. They do not send chat text. See [verification](VERIFICATION.md#game-checks) for the setup and the vanilla-server command.

For the separate-pack test, set `SERVER_CLOT` to a matching-platform, server-only Crops Love Rain 0.1.1 build for Marrow 0.3.26. Supply the client and server separately. The following commands stage the portable source on the client.

```sh
mkdir -p build
python3 tests/multiplayer.py >build/remote.json
marrow-fleet run --hosts "$FLEET_HOST" --schedule queue --marrow-runtime 0.3.26 \
    --kind multiplayer --timeout 420 --mp-width 960 --mp-height 600 \
    --mod "$SERVER_CLOT" --client-mod mod --client Tester=build/remote.json --out-dir build/remote
python3 tests/check_multiplayer.py build/remote
```

Repeat with separate output directories using `--bindings` and `--profiles` on the generator and the matching `--mode` on the checker. For the native variant, use `--native`, `--mode native`, `--client-mod build/native-source` and `--vanilla-server` without a server mod. The game scenarios exercise live key changes, conflicts, chat, a focused recipe search field, reconnects and server-side inventory counts. The client has one active mod on successful joins to the server-only pack. The server mod does not run on the client.
