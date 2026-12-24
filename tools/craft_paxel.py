#!/usr/bin/env python3
"""Craft all eleven Mekanism: Tools paxel recipes in a real crafting table.

Each jar `mekanismtools:paxel` recipe is the shaped pattern

    A P S        A = <material> axe, P = <material> pickaxe,
     R           S = <material> shovel (the material's OWN tools, not
     R           materials), R = c:rods/wooden (2 sticks) — except steel,
                 whose R is `#c:ingots/iron` (2 iron ingots).
                  -> mekanismtools:<material>_paxel x1

carried here as `minecraft:crafting_shaped`. Every case asserts the
parsed result slot (id, count, and `max_damage`/`durability_left` =
2x the material's documented uses), takes the result, and asserts the
grid is empty and every input was consumed (inventory counts 0).

Controls that must stay empty:
  - mixed materials: steel axe + steel pickaxe + osmium shovel + 2 iron
    ingots (the shovel is the wrong material's);
  - wrong rod: the three steel tools + 2 sticks (steel's R is iron, and
    sticks are not in `#c:ingots/iron`).

SELFTEST=1 inverts the steel expectation to the diamond template's
durability (1561 instead of the documented 1000 = 2x500), which MUST
fail — the live counterfactual for the parsed read-back.

The damaged-tools case is the recipe kind's own rule: three steel tools
given at half of their 500 uses plus 2 iron ingots must assemble a steel
paxel with durability_left 500 (max_damage 1000). SELFTEST=1 expects the
fresh 1000 instead, which MUST fail. The leg runs before the stats phase
in tools/e2e.sh so that inversion is the run's first failure.

Reopen semantics (hardened after run 49825956329's aim flake). A menu
that closes mid-case loses its grid, so the case is restarted from a
fresh setup instead of continuing on a half-placed grid; `open_table`
re-verifies the table block, clears a stale/death screen and tries the
four standing sides in turn (the flake was a post-reopen interact
answering "no face of block [6, 80, 2] is visible from here" three
times from the one spot). One deliberate mid-case close on the first
steel case (the drill) exercises the whole path on every run.

Called by tools/e2e.sh like tools/craft_check.py (slots 100-108
row-major, result 200). Exits 1 listing every failure after running all
cases.
"""
import json
import os
import subprocess
import sys

APEX = [100]
MID = [101]
SHOVEL = [102]
RODS = [104, 107]
STICK = "minecraft:stick"
IRON = "minecraft:iron_ingot"
SELFTEST = os.environ.get("SELFTEST", "0") == "1"
# Steel paxel: documented 2*500 = 1000; SELFTEST expects the diamond
# pickaxe template's 1561 (its template) instead, which must fail.
STEEL_WANT_MAX = 1561 if SELFTEST else 1000
# One case is deliberately interrupted once so the reopen path runs on
# every hosted run instead of only when the flake strikes.
DRILL_CASE = "steel"


class MenuClosed(Exception):
    """The crafting-table menu closed mid-case: its grid is lost, restart the case."""

# (label, axe, pickaxe, shovel, rod item, result id, documented max_damage)
CASES = [
    ("steel", "mekanismtools:steel_axe", "mekanismtools:steel_pickaxe",
     "mekanismtools:steel_shovel", IRON, "mekanismtools:steel_paxel", 1000),
    ("bronze", "mekanismtools:bronze_axe", "mekanismtools:bronze_pickaxe",
     "mekanismtools:bronze_shovel", STICK, "mekanismtools:bronze_paxel", 750),
    ("lapis_lazuli", "mekanismtools:lapis_lazuli_axe",
     "mekanismtools:lapis_lazuli_pickaxe", "mekanismtools:lapis_lazuli_shovel",
     STICK, "mekanismtools:lapis_lazuli_paxel", 256),
    ("osmium", "mekanismtools:osmium_axe", "mekanismtools:osmium_pickaxe",
     "mekanismtools:osmium_shovel", STICK, "mekanismtools:osmium_paxel", 2048),
    ("refined_glowstone", "mekanismtools:refined_glowstone_axe",
     "mekanismtools:refined_glowstone_pickaxe",
     "mekanismtools:refined_glowstone_shovel", STICK,
     "mekanismtools:refined_glowstone_paxel", 768),
    ("refined_obsidian", "mekanismtools:refined_obsidian_axe",
     "mekanismtools:refined_obsidian_pickaxe",
     "mekanismtools:refined_obsidian_shovel", STICK,
     "mekanismtools:refined_obsidian_paxel", 8192),
    ("wood", "minecraft:wooden_axe", "minecraft:wooden_pickaxe",
     "minecraft:wooden_shovel", STICK, "mekanismtools:wood_paxel", 118),
    ("stone", "minecraft:stone_axe", "minecraft:stone_pickaxe",
     "minecraft:stone_shovel", STICK, "mekanismtools:stone_paxel", 262),
    ("iron", "minecraft:iron_axe", "minecraft:iron_pickaxe",
     "minecraft:iron_shovel", STICK, "mekanismtools:iron_paxel", 500),
    ("gold", "minecraft:golden_axe", "minecraft:golden_pickaxe",
     "minecraft:golden_shovel", STICK, "mekanismtools:gold_paxel", 64),
    ("diamond", "minecraft:diamond_axe", "minecraft:diamond_pickaxe",
     "minecraft:diamond_shovel", STICK, "mekanismtools:diamond_paxel", 3122),
]


def main() -> None:
    sock, ctl, x, y, z = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]

    def run(*args):
        out = subprocess.run([ctl, "--socket", sock, *args], text=True, capture_output=True)
        try:
            return json.loads(out.stdout)
        except json.JSONDecodeError:
            raise SystemExit(f"ctl {' '.join(args)}: {out.stdout}{out.stderr}")

    def try_run(*args):
        out = subprocess.run([ctl, "--socket", sock, *args], text=True, capture_output=True)
        return out.returncode, out.stdout, out.stderr

    def wait(ticks=4):
        run("wait", str(ticks))

    def table_screen():
        # The crafting table is the 3x3 menu; the player inventory's grid is
        # 2x2 (craft_size 2), so a slots reply with a smaller grid is some
        # other menu, not the table.
        screen = run("screen")
        if "slots" not in screen:
            return None
        size = screen.get("craft_size")
        if size is not None and size != 3:
            return None
        return screen

    def slots():
        screen = table_screen()
        if screen is None:
            # The grid is gone with the menu; restarting the case is the only
            # correct recovery (a reopen would leave a half-placed grid).
            raise MenuClosed("the crafting-table menu closed")
        return screen["slots"]

    def find(item):
        for slot in slots():
            if slot.get("item") == item:
                return slot["slot"]
        raise SystemExit(f"missing ingredient {item} in the inventory")

    def open_table():
        # Each attempt re-verifies what run 49825956329's flake contradicted:
        # the table block exists, the player stands on a spot beside it, and
        # the eye ray reaches one of its faces. A failed aim changes the
        # standing side instead of repeating the same interact.
        screen = run("screen")
        label = screen.get("screen") or ""
        if label not in ("playing", ""):
            print(f"debug stale screen before reopening: {label!r}; clearing it")
            if label == "dead":
                run("respawn")
            else:
                run("close")
            wait(5)
        spots = [
            (float(x) - 0.5, float(z) + 0.5),  # west (the original spot)
            (float(x) + 1.5, float(z) + 0.5),  # east
            (float(x) + 0.5, float(z) - 0.5),  # north
            (float(x) + 0.5, float(z) + 1.5),  # south
        ]
        for attempt in range(2 * len(spots)):
            if table_screen() is not None:
                return
            block = run("block", x, y, z).get("block")
            if block != "minecraft:crafting_table":
                print(f"debug the table at {x},{y},{z} reads {block!r}; replacing it")
                run("setblock", x, y, z, "minecraft:crafting_table")
                wait(2)
            px, pz = spots[attempt % len(spots)]
            run("tp", str(px), str(y), str(pz))
            wait(3)
            st = run("state")
            print(f"debug reopen attempt {attempt + 1}: "
                  f"stand={(st.get('player') or {}).get('position')} "
                  f"yaw={st.get('yaw')} pitch={st.get('pitch')} "
                  f"screen={st.get('screen')}")
            print(f"debug reopen interact {attempt + 1}:",
                  run("interact", x, y, z))
            wait(5)
        print("debug: every reopen attempt missed; the case will restart")

    def result():
        stack = [s for s in slots() if s["slot"] == 200]
        if not stack or not stack[0].get("item"):
            return None
        return stack[0]

    def grid_items():
        return {s["slot"]: s.get("item") for s in slots() if 100 <= s.get("slot", -1) <= 108}

    def place(item, targets):
        slot = find(item)
        run("click-slot", str(slot))
        wait(1)
        for target in targets:
            run("click-slot", str(target), "right")
            wait(1)
        run("click-slot", str(slot))
        wait(2)
        # A click that did not land must never read as a wrong recipe later.
        grid = grid_items()  # raises MenuClosed when the menu closed under us
        missing = [t for t in targets if grid.get(t) != item]
        if missing:
            raise SystemExit(f"{item} did not land in grid slots {missing}: {grid}")

    def count(item):
        return run("inventory").get("counts", {}).get(item, 0)

    def setup(items):
        try:
            run("close")
        except SystemExit:
            pass
        wait(5)
        run("setblock", x, y, z, "minecraft:air")
        run("setblock", x, y, z, "minecraft:crafting_table")
        wait(2)
        print("debug tp:", run("command", f"tp @s {float(x) - 0.5} {y} {float(z) + 0.5}"))
        wait(3)
        run("command", "clear @s")
        for entry in items:
            item, n = entry[0], entry[1]
            damage = entry[2] if len(entry) > 2 else None
            if damage is None:
                rc, so, se = try_run("give", item, str(n))
                print(f"give {n} {item}: rc={rc} {so.strip()[:160]}")
            else:
                # ctl give takes no components: the console form does
                # (`give @s <item>[damage=<n>]`, the vanilla item argument).
                reply = run("command", f"give @s {item}[damage={damage}]")
                print(f"give {item}[damage={damage}]: {json.dumps(reply)[:160]}")
        wait(3)
        open_table()

    failures = []

    def craft_case(label, axe, pick, shovel, rod, want_id, want_max):
        if label == "steel":
            want_max = STEEL_WANT_MAX
        for attempt in (1, 2, 3):
            try:
                craft_once(label, axe, pick, shovel, rod, want_id, want_max,
                           drill=(attempt == 1))
                return
            except MenuClosed as closed:
                print(f"debug {label} attempt {attempt}: {closed}; "
                      f"restarting the case from a fresh grid")
        failures.append(f"{label}: the crafting menu kept closing; not proven")

    def craft_once(label, axe, pick, shovel, rod, want_id, want_max, drill):
        setup([(axe, 1), (pick, 1), (shovel, 1), (rod, 2)])
        place(axe, APEX)
        if drill and label == DRILL_CASE:
            # The drill: closing the table now loses the placed grid, so the
            # case can only pass if the menu close is detected, the case
            # restarts and open_table re-aims successfully.
            print(f"debug drill: closing the table mid-{label}; the reopen "
                  f"path must recover")
            run("close")
            wait(3)
        place(pick, MID)
        place(shovel, SHOVEL)
        place(rod, RODS)
        got = result()
        print(f"{label} paxel ->", json.dumps(got))
        if not got or got.get("item") != want_id or got.get("count") != 1:
            failures.append(f"{label}: expected 1 {want_id}, got {got}")
            return
        got_max = got.get("max_damage")
        got_left = got.get("durability_left")
        print(f"{label} paxel durability: max_damage={got_max} "
              f"durability_left={got_left} (want {want_max})")
        if label == "steel" and SELFTEST:
            print("SELFTEST: expecting the diamond template's 1561 for the "
                  "steel paxel (must fail)")
        if got_max != want_max or got_left != want_max:
            marker = " (selftest, must fail)" if SELFTEST else ""
            failures.append(
                f"{label} paxel max_damage/durability_left read "
                f"{got_max!r}/{got_left!r}, expected {want_max}{marker}")
        run("click-slot", "200")
        wait(5)
        grid = grid_items()
        print(f"grid after taking the {label} result:", json.dumps(grid))
        if any(grid.values()):
            failures.append(f"grid not empty after crafting the {label} paxel: {grid}")
        run("click-slot", "9")
        wait(3)
        counts = run("inventory").get("counts", {})
        print(f"inventory counts after {label} craft:",
              json.dumps({k: counts.get(k, 0)
                          for k in (axe, pick, shovel, rod, want_id)}))
        if counts.get(want_id, 0) < 1:
            failures.append(f"crafted {label} paxel reached the inventory "
                            f"as {counts.get(want_id, 0)}, not 1")
        for item in (axe, pick, shovel, rod):
            if counts.get(item, 0) != 0:
                failures.append(f"{label} craft did not fully consume "
                                f"{item}: {counts.get(item, 0)} left")

    def empty_control(label, items, placements):
        for attempt in (1, 2, 3):
            try:
                setup(items)
                for item, targets in placements:
                    place(item, targets)
                got = result()
                print(f"{label} ->", json.dumps(got))
                if got is not None:
                    failures.append(f"{label}: control crafted {got['item']} "
                                    f"x{got.get('count')}")
                return
            except MenuClosed as closed:
                print(f"debug {label} attempt {attempt}: {closed}; restarting")
        failures.append(f"{label}: the crafting menu kept closing; not proven")

    def damaged_case():
        # The recipe kind's rule: assemble scales the paxel by the component
        # tools' remaining durability. Three steel tools at half of their 500
        # uses keep exactly half of the paxel's 1000.
        half = 250
        for attempt in (1, 2, 3):
            try:
                setup([("mekanismtools:steel_axe", 1, half),
                       ("mekanismtools:steel_pickaxe", 1, half),
                       ("mekanismtools:steel_shovel", 1, half),
                       (IRON, 2)])
                place("mekanismtools:steel_axe", APEX)
                place("mekanismtools:steel_pickaxe", MID)
                place("mekanismtools:steel_shovel", SHOVEL)
                place(IRON, RODS)
                got = result()
                print("steel (damaged) paxel ->", json.dumps(got))
                if not got or got.get("item") != "mekanismtools:steel_paxel":
                    failures.append(
                        f"damaged steel tools: expected a steel paxel, got {got}")
                    return
                want = 1000 if SELFTEST else 500
                if got.get("max_damage") != 1000 or got.get("durability_left") != want:
                    marker = " (selftest, must fail)" if SELFTEST else ""
                    failures.append(
                        "damaged steel paxel max_damage/durability_left read "
                        f"{got.get('max_damage')!r}/{got.get('durability_left')!r}, "
                        f"expected 1000/{want}{marker}")
                run("click-slot", "200")
                wait(5)
                grid = grid_items()
                if any(grid.values()):
                    failures.append(f"damaged paxel: grid not empty after take: {grid}")
                run("click-slot", "9")
                wait(3)
                counts = run("inventory").get("counts", {})
                if counts.get("mekanismtools:steel_paxel", 0) < 1:
                    failures.append("the damaged-tools paxel did not reach the inventory")
                for item in ("mekanismtools:steel_axe", "mekanismtools:steel_pickaxe",
                             "mekanismtools:steel_shovel", IRON):
                    if counts.get(item, 0) != 0:
                        failures.append(
                            f"damaged paxel craft left {counts.get(item, 0)} {item}")
                return
            except MenuClosed as closed:
                print(f"debug damaged steel attempt {attempt}: {closed}; restarting")
        failures.append("damaged steel: the crafting menu kept closing; not proven")

    damaged_case()
    for case in CASES:
        craft_case(*case)

    # Wrong-combo differentials on the steel recipe.
    empty_control(
        "mixed materials (steel axe/pickaxe + osmium shovel + 2 iron)",
        [("mekanismtools:steel_axe", 1), ("mekanismtools:steel_pickaxe", 1),
         ("mekanismtools:osmium_shovel", 1), (IRON, 2)],
        [("mekanismtools:steel_axe", APEX),
         ("mekanismtools:steel_pickaxe", MID),
         ("mekanismtools:osmium_shovel", SHOVEL),
         (IRON, RODS)],
    )
    empty_control(
        "wrong rod (three steel tools + 2 sticks)",
        [("mekanismtools:steel_axe", 1), ("mekanismtools:steel_pickaxe", 1),
         ("mekanismtools:steel_shovel", 1), (STICK, 2)],
        [("mekanismtools:steel_axe", APEX),
         ("mekanismtools:steel_pickaxe", MID),
         ("mekanismtools:steel_shovel", SHOVEL),
         (STICK, RODS)],
    )

    run("close")
    wait(3)
    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "paxel recipe PASS: all 11 paxels craft from their own axe + "
        "pickaxe + shovel + 2 rods (iron ingots for steel) with parsed "
        "output id/count/max_damage, grid empty and inputs consumed; "
        "mixed-materials and wrong-rod steel controls stay empty; "
        "half-damaged steel tools keep half the paxel's durability (500 of 1000)"
    )


if __name__ == "__main__":
    main()
