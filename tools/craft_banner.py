#!/usr/bin/env python3
"""Craft all six Mekanism: Tools banner shields in a real crafting table.

The jar's one `mekanismtools:banner_shield` custom recipe
(`MekBannerShieldRecipe`, a CustomRecipe) matches exactly one banner
and one undecorated mek shield anywhere in the grid and copies the
banner's `minecraft:banner_patterns` layers and its
`minecraft:base_color` onto a copy of the shield, consuming the
banner. It is carried here as six `minecraft:crafting_special_
shielddecoration` recipes (one per material shield, mirroring
vanilla's shield_decoration recipe). Each case gives a patterned
banner (pattern layers are not give-able by id alone, so the banner
is given with its `banner_patterns` component by console command),
asserts the parsed result slot (shield id, count 1, the material's
documented shield `max_damage`, and the result stack's `components`
SNBT carrying the banner's pattern layer and base colour), takes the
result, and asserts the grid is empty and the banner was consumed.

Controls that must stay empty:
  - an already decorated shield + a patterned banner (the shield is
    not bare, so it cannot be decorated again);
  - shield + stick (the second item is not a banner);
  - shield + patterned banner + dirt (a third stack refuses, as in
    MekBannerShieldRecipe.matches);
  - shield alone (no banner).

SELFTEST=1 inverts the steel case's expected pattern layer
(`minecraft:skull` instead of the given `minecraft:cross`), which
MUST fail — the live counterfactual for the pattern-component
read-back. This leg runs before the stats phase in tools/e2e.sh, so
the inversion is reached in a plain SELFTEST=1 run.

Called by tools/e2e.sh like tools/craft_paxel.py (slots 100-108
row-major, result 200). Exits 1 listing every failure after running
all cases.
"""
import json
import os
import subprocess
import sys

SHIELD_CELL = [100]
BANNER_CELL = [101]
EXTRA_CELL = [102]
STICK = "minecraft:stick"
DIRT = "minecraft:dirt"
SELFTEST = os.environ.get("SELFTEST", "0") == "1"

# (label, shield id, documented shield max_damage, banner id,
#  pattern layer id, layer colour, expected base_color)
CASES = [
    ("steel", "mekanismtools:steel_shield", 448, "minecraft:red_banner",
     "minecraft:cross", "white", "red"),
    ("bronze", "mekanismtools:bronze_shield", 403, "minecraft:blue_banner",
     "minecraft:stripe_bottom", "yellow", "blue"),
    ("lapis_lazuli", "mekanismtools:lapis_lazuli_shield", 224,
     "minecraft:white_banner", "minecraft:border", "black", "white"),
    ("osmium", "mekanismtools:osmium_shield", 672, "minecraft:cyan_banner",
     "minecraft:circle", "lime", "cyan"),
    ("refined_glowstone", "mekanismtools:refined_glowstone_shield", 381,
     "minecraft:yellow_banner", "minecraft:rhombus", "red", "yellow"),
    ("refined_obsidian", "mekanismtools:refined_obsidian_shield", 1680,
     "minecraft:black_banner", "minecraft:triangle_top", "white", "black"),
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

    def slots():
        screen = run("screen")
        if "slots" not in screen:
            raise SystemExit(f"no menu is open: {screen}")
        return screen["slots"]

    def find(item):
        for slot in slots():
            if slot.get("item") == item:
                return slot["slot"]
        raise SystemExit(f"missing ingredient {item} in the inventory")

    def open_table():
        wait()
        print("debug interact:", run("interact", x, y, z))
        wait(5)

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

    def count(item):
        return run("inventory").get("counts", {}).get(item, 0)

    def give_patterned_banner(banner, pattern, layer_color):
        cmd = (f'give @s {banner}[minecraft:banner_patterns='
               f'[{{pattern:"{pattern}",color:"{layer_color}"}}]] 1')
        rc, so, se = try_run("command", cmd)
        print(f"give patterned banner ({cmd}): rc={rc} {so.strip()[:200]} {se.strip()[:120]}")

    def setup(shield, banner=None, pattern=None, layer_color=None, extras=()):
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
        rc, so, se = try_run("give", shield, "1")
        print(f"give {shield}: rc={rc} {so.strip()[:160]}")
        if banner is not None:
            give_patterned_banner(banner, pattern, layer_color)
        for item, n in extras:
            rc, so, se = try_run("give", item, str(n))
            print(f"give {n} {item}: rc={rc} {so.strip()[:160]}")
        wait(3)
        open_table()

    failures = []

    def craft_case(label, shield, want_max, banner, pattern, layer_color, base_color):
        want_pattern = pattern
        if label == "steel" and SELFTEST:
            want_pattern = "minecraft:skull"
            print("SELFTEST: expecting the steel shield to carry "
                  "minecraft:skull instead of the given "
                  f"{pattern} (must fail)")
        setup(shield, banner, pattern, layer_color)
        if count(banner) < 1:
            failures.append(f"{label}: patterned banner {banner} was not "
                            f"given (inventory count {count(banner)})")
            return
        place(shield, SHIELD_CELL)
        place(banner, BANNER_CELL)
        got = result()
        print(f"{label} banner shield ->", json.dumps(got))
        if not got or got.get("item") != shield or got.get("count") != 1:
            failures.append(f"{label}: expected 1 {shield}, got {got}")
            return
        got_max = got.get("max_damage")
        got_left = got.get("durability_left")
        print(f"{label} shield durability: max_damage={got_max} "
              f"durability_left={got_left} (want {want_max})")
        if got_max != want_max or got_left != want_max:
            failures.append(
                f"{label} shield max_damage/durability_left read "
                f"{got_max!r}/{got_left!r}, expected {want_max}")
        comps = got.get("components") or ""
        print(f"{label} shield components: {comps}")
        for want, what in ((want_pattern, "pattern layer"),
                           (layer_color, "layer colour"),
                           ("base_color", "base_color key"),
                           (base_color, "base colour value")):
            if want not in comps:
                failures.append(
                    f"{label} shield components do not carry the {what} "
                    f"{want!r}: {comps!r}")
        run("click-slot", "200")
        wait(5)
        grid = grid_items()
        print(f"grid after taking the {label} result:", json.dumps(grid))
        if any(grid.values()):
            failures.append(f"grid not empty after crafting the {label} "
                            f"banner shield: {grid}")
        run("click-slot", "9")
        wait(3)
        counts = run("inventory").get("counts", {})
        print(f"inventory counts after {label} craft:",
              json.dumps({k: counts.get(k, 0) for k in (shield, banner)}))
        if counts.get(shield, 0) < 1:
            failures.append(f"crafted {label} shield reached the inventory "
                            f"as {counts.get(shield, 0)}, not 1")
        if counts.get(banner, 0) != 0:
            failures.append(f"{label} craft did not consume the banner "
                            f"{banner}: {counts.get(banner, 0)} left")

    def empty_control(label, shield, placements, banner=None, pattern=None,
                      layer_color=None, extras=(), shield_cmd=None):
        if shield_cmd is not None:
            # Give the shield with components by console command (used for
            # the already-decorated shield).
            try:
                run("close")
            except SystemExit:
                pass
            wait(5)
            run("setblock", x, y, z, "minecraft:air")
            run("setblock", x, y, z, "minecraft:crafting_table")
            wait(2)
            print("debug tp:", run("command",
                                   f"tp @s {float(x) - 0.5} {y} {float(z) + 0.5}"))
            wait(3)
            run("command", "clear @s")
            rc, so, se = try_run("command", shield_cmd)
            print(f"give decorated shield ({shield_cmd}): rc={rc} "
                  f"{so.strip()[:200]} {se.strip()[:120]}")
            if banner is not None:
                give_patterned_banner(banner, pattern, layer_color)
            for item, n in extras:
                rc, so, se = try_run("give", item, str(n))
                print(f"give {n} {item}: rc={rc} {so.strip()[:160]}")
            wait(3)
            open_table()
        else:
            setup(shield, banner, pattern, layer_color, extras)
        for item, targets in placements:
            place(item, targets)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if got is not None:
            failures.append(f"{label}: control crafted {got['item']} "
                            f"x{got.get('count')}")

    for case in CASES:
        craft_case(*case)

    # Differentials on the steel recipe.
    empty_control(
        "already-decorated shield + patterned banner (steel)",
        "mekanismtools:steel_shield",
        [("mekanismtools:steel_shield", SHIELD_CELL),
         ("minecraft:red_banner", BANNER_CELL)],
        banner="minecraft:red_banner", pattern="minecraft:cross",
        layer_color="white",
        # Non-empty banner_patterns is the decorated state both recipes
        # refuse (MekBannerShieldRecipe.matches and the pin's
        # ShieldDecoration guard alike); base_color is not needed here.
        shield_cmd=('give @s mekanismtools:steel_shield'
                    '[minecraft:banner_patterns=[{pattern:"minecraft:cross",'
                    'color:"white"}]] 1'),
    )
    empty_control(
        "shield + stick (steel)",
        "mekanismtools:steel_shield",
        [("mekanismtools:steel_shield", SHIELD_CELL),
         (STICK, BANNER_CELL)],
        extras=[(STICK, 1)],
    )
    empty_control(
        "shield + patterned banner + dirt, three stacks (steel)",
        "mekanismtools:steel_shield",
        [("mekanismtools:steel_shield", SHIELD_CELL),
         ("minecraft:red_banner", BANNER_CELL),
         (DIRT, EXTRA_CELL)],
        banner="minecraft:red_banner", pattern="minecraft:cross",
        layer_color="white",
        extras=[(DIRT, 1)],
    )
    empty_control(
        "shield alone (steel)",
        "mekanismtools:steel_shield",
        [("mekanismtools:steel_shield", SHIELD_CELL)],
    )

    run("close")
    wait(3)
    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "banner shield recipe PASS: all six material shields craft from "
        "one patterned banner + the bare shield with parsed output "
        "id/count/max_damage and pattern components on the result, grid "
        "empty and banner consumed; already-decorated, stick, "
        "three-stack and shield-alone controls stay empty"
    )


if __name__ == "__main__":
    main()
