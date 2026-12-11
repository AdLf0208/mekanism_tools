#!/usr/bin/env python3
"""Craft the osmium shaped recipes of Mekanism: Tools against the parent's
`mekanism:ingot_osmium` (`c:ingots/osmium`), in a real crafting table.

Modes (argv[6], default `both`):

- `both` (game carrying BOTH delivered packages): the parent ingot is
  give-able, and
    1. 3x mekanism:ingot_osmium + 2 sticks -> 1 mekanismtools:osmium_pickaxe
       (parsed result slot), the output reaches the inventory, the grid is
       empty afterwards and the inventory holds 0 ingots / 0 sticks
       (ingredients consumed); the crafted stack's result-slot
       `max_damage`/`durability_left` read back parsed (1024 documented;
       SELFTEST=1 expects the iron template's 250 instead, which MUST fail
       — the live counterfactual);
    2. 2 ingots with a gap in the head row (cells 100,102) + 2 sticks ->
       empty (the missing-ingot differential; contiguous 2 would be the
       osmium hoe pattern, so the gap is load-bearing);
    3. 5x ingot_osmium -> 1 mekanismtools:osmium_helmet, consumed.
- `tools-only` (game carrying only mekanismtools): `give
  mekanism:ingot_osmium` is refused (count stays 0) and a sticks-only grid
  stays empty — without the parent package the osmium recipes cannot craft.

Called by tools/e2e.sh with the open game's control socket, like
tools/craft_check.py (slots 100-108 row-major, result 200). Exits 1 with the
observed result on the first mismatch class (all failures collected, then
reported).
"""
import json
import os
import subprocess
import sys

PICK_HEAD = [100, 101, 102]
PICK_HEAD_GAPPED = [100, 102]
PICK_RODS = [104, 107]
HELMET = [100, 101, 102, 103, 105]
INGOT = "mekanism:ingot_osmium"
STICK = "minecraft:stick"
PICKAXE = "mekanismtools:osmium_pickaxe"
HELMET_ITEM = "mekanismtools:osmium_helmet"
SELFTEST = os.environ.get("SELFTEST", "0") == "1"
WANT_MAX_DAMAGE = 250 if SELFTEST else 1024


def main() -> None:
    sock, ctl, x, y, z = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
    mode = sys.argv[6] if len(sys.argv) > 6 else "both"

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
        for item, n in items:
            rc, so, se = try_run("give", item, str(n))
            print(f"give {n} {item}: rc={rc} {so.strip()[:160]}")
        wait(3)
        open_table()

    failures = []

    def check(label, items, placements, want_item, want_count):
        setup(items)
        for item, targets in placements:
            place(item, targets)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if not got or got.get("item") != want_item or got.get("count") != want_count:
            failures.append(f"{label}: expected {want_count} {want_item}, got {got}")
            return None
        return got

    def empty_control(label, items, placements):
        setup(items)
        for item, targets in placements:
            place(item, targets)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if got is not None:
            failures.append(f"{label}: control crafted {got['item']} x{got.get('count')}")

    if mode == "tools-only":
        # The parent ingot must not exist in this game, and the osmium
        # pickaxe grid (sticks only, no ingot can be placed) stays empty.
        setup([(INGOT, 3), (STICK, 2)])
        n = count(INGOT)
        print(f"tools-only: {INGOT} count after attempted give of 3: {n}")
        if n != 0:
            failures.append(f"tools-only game holds {n} {INGOT}, so the parent id came from this package")
        place(STICK, PICK_RODS)
        got = result()
        print("tools-only sticks-only grid ->", json.dumps(got))
        if got is not None:
            failures.append(f"tools-only sticks-only grid crafted {got['item']}")
        run("close")
        wait(3)
        if failures:
            for f in failures:
                print(f"FAIL: {f}", file=sys.stderr)
            raise SystemExit(1)
        print("osmium tools-only PASS: parent ingot refused (count 0), sticks-only grid empty")
        return

    if mode != "both":
        raise SystemExit(f"unknown mode {mode!r} (want both|tools-only)")

    # 1. The real osmium pickaxe recipe: 3 parent ingots + 2 sticks.
    got = check(
        "3x ingot_osmium + 2 sticks",
        [(INGOT, 3), (STICK, 2)],
        [(INGOT, PICK_HEAD), (STICK, PICK_RODS)],
        PICKAXE,
        1,
    )
    if got:
        # Parsed result-slot shape (components/durability fields if present).
        print("osmium pickaxe result slot:", json.dumps(got))
        run("click-slot", "200")
        wait(5)
        grid = grid_items()
        print("grid after taking the result:", json.dumps(grid))
        if any(grid.values()):
            failures.append(f"grid not empty after crafting the osmium pickaxe: {grid}")
        run("click-slot", "9")
        wait(3)
        inv = run("inventory")
        counts = inv.get("counts", {})
        print("inventory counts after craft:", json.dumps(
            {k: counts.get(k, 0) for k in (INGOT, STICK, PICKAXE)}))
        if counts.get(PICKAXE, 0) < 1:
            failures.append(f"crafted osmium pickaxe reached the inventory as {counts.get(PICKAXE, 0)}, not 1")
        if counts.get(INGOT, 0) != 0:
            failures.append(f"ingot_osmium not fully consumed: {counts.get(INGOT, 0)} left")
        if counts.get(STICK, 0) != 0:
            failures.append(f"sticks not fully consumed: {counts.get(STICK, 0)} left")
        # Parsed durability readiness of the crafted stack itself: the
        # result slot carries max_damage + durability_left (1024/1024).
        # (A held-slot read-back cannot reach it: the crafted pickaxe is
        # deposited in main-inventory slot 9 and `ctl select` only reaches
        # hotbar slots 1-9 — measured held={} after select here.)
        got_max = got.get("max_damage")
        got_left = got.get("durability_left")
        print(f"crafted pickaxe durability: max_damage={got_max} durability_left={got_left} (want {WANT_MAX_DAMAGE})")
        if SELFTEST:
            print(f"SELFTEST: expecting the iron template's 250 for the osmium pickaxe (must fail)")
        if got_max != WANT_MAX_DAMAGE or got_left != WANT_MAX_DAMAGE:
            failures.append(
                f"osmium pickaxe max_damage/durability_left read {got_max!r}/{got_left!r}, "
                f"expected {WANT_MAX_DAMAGE} ({'SELFTEST inversion' if SELFTEST else 'documented osmium uses'})")

    # 2. Missing-ingot differential: 2 ingots gapped in the head row.
    empty_control(
        "2x ingot_osmium gapped + 2 sticks",
        [(INGOT, 2), (STICK, 2)],
        [(INGOT, PICK_HEAD_GAPPED), (STICK, PICK_RODS)],
    )

    # 3. One more osmium item, cheap: the helmet (5 ingots).
    got = check(
        "5x ingot_osmium",
        [(INGOT, 5)],
        [(INGOT, HELMET)],
        HELMET_ITEM,
        1,
    )
    if got:
        run("click-slot", "200")
        wait(5)
        run("click-slot", "9")
        wait(3)
        counts = run("inventory").get("counts", {})
        print("inventory counts after helmet craft:", json.dumps(
            {k: counts.get(k, 0) for k in (INGOT, HELMET_ITEM)}))
        if counts.get(HELMET_ITEM, 0) < 1:
            failures.append(f"crafted osmium helmet reached the inventory as {counts.get(HELMET_ITEM, 0)}, not 1")
        if counts.get(INGOT, 0) != 0:
            failures.append(f"ingot_osmium not fully consumed by helmet: {counts.get(INGOT, 0)} left")

    run("close")
    wait(3)
    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "osmium recipe PASS: 3x mekanism:ingot_osmium + 2 sticks -> mekanismtools:osmium_pickaxe x1 "
        "(ingredients consumed, grid empty, result-slot max_damage/durability_left 1024); "
        "gapped 2-ingot control empty; 5x ingot_osmium -> osmium_helmet x1 consumed"
    )


if __name__ == "__main__":
    main()
