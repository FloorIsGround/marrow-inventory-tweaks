# Sorting rules and item groups

Open **… → Edit sorting rules** in your inventory. Replace the draft with the following example and choose **Save**.

```text
D LOCKED
D1 pickaxe
D2 sword
A9 FROZEN
B1-C3v block
Ar food
```

* **D** is the hotbar. Its first two cells get a pickaxe and sword if available. Other hotbar items stay put and accept matching top-ups.
* **A9** is the top right cell of the bag. It stays untouched, even if empty.
* The rectangle from **B1** to **C3** fills by columns, starting at B1, C1, B2 and C2. Food fills row A from the right, skipping A9.

## Addresses

The top three bag rows are A, B and C. The hotbar is D. Columns run from 1 on the left to 9 on the right. An address and a single keyword make one rule. Case is ignored. A hash starts a comment.

| Address | Visit order | Priority |
| --- | --- | --- |
| `C4` | One cell | Highest |
| `2` or `2r` | D2 to A2, or A2 to D2 | Second |
| `A` or `Ar` | A1 to A9, or A9 to A1 | Third |
| `A1-B3` | A1, A2, A3, B1, B2, B3 | Fourth |
| `B3-A1v` | B3, A3, B2, A2, B1, A1 | Fourth |

Append `r` to reverse a row, column or rectangle. Append `v` to visit a rectangle by columns. Within one priority, earlier rules get the first choice. Remaining unlocked space fills in item order.

`LOCKED` keeps a cell out of the general sort. Matching stacks can top it up. A higher-priority rule can use the locked cell as its own destination. An explicit movement shortcut can still move a locked stack. `FROZEN` excludes a cell from the mod's sorting, transfer plans, pickup routing, armor selection and refill. Vanilla and other mods retain their own controls.

## Names and the item tree

Use an exact ID such as `minecraft:iron_pickaxe`, a short item name such as `ironPickaxe`, or a group such as `pickaxe`, `sword`, `tools`, `weapons`, `armor`, `equipment`, `food`, `block`, `resources` or `stuff`. An unknown word simply has no matches. Use the full namespaced ID for an item from another mod.

Open **Edit item tree** and enter

```text
camp = torch apple
ores = raw_iron raw_copper raw_gold
```

Now `A camp` will prefer torches and then apples in row A. Tree entries also take precedence in the general order, including chests. Items can be in several groups. The first appearance of each item sets its rank. A custom group takes precedence over a built-in word of the same name, except that `stuff` always matches everything.

The editor also recognizes a small XML subset for nested groups. The following defines `camp`, `light` and `snack`.

```xml
<stuff>
  <camp>
    <light id="minecraft:torch"/>
    <snack id="apple"/>
  </camp>
</stuff>
```

Use one group definition or tag per line. Adjacent tags are accepted. Leaf tags require exactly one `id` attribute. This parser does not resolve external files, numeric legacy IDs, damage ranges, tags, NBT or ore dictionary entries. Use current IDs and short aliases instead of pasting an entire legacy tree.

## Profiles and persistence

Start a new profile with a name followed by a colon. Each profile has its own locks. For example

```text
Mining:
D LOCKED
D1 pickaxe
A9 camp

Building:
D LOCKED
D1 stone
A block
```

Hold **2** and press the sort key to use Building. In a menu, move the pointer away from slots before pressing a number so vanilla won't swap a stack. Holding the sort key cycles profiles at one-second intervals. Saving rules selects the first profile again.

The maximum is nine profiles. Names can use up to 32 bytes. The rules and tree each allow 128 lines of up to 192 bytes per line. The editor reports the first syntax error and disables Save until it is fixed. Reset and discarding a changed draft each require confirmation. If externally edited settings fail to parse, the mod freezes the player grid until the settings are corrected.
