#!/usr/bin/env python3
"""Apply armour trims in a real smithing table + read back all 240 combos.

The jar ships no trim recipes of its own: trims are vanilla's generic
`minecraft:smithing_trim` recipes (template + a `#minecraft:trimmable_armor`
base + a `#minecraft:trim_materials` addition), and this port's 24 armour
pieces enter that tag through the jar-carried head/chest/leg/foot_armor
values. What this slice carries is the visual half: one `minecraft:select`
item definition per piece (on `minecraft:trim_material`) over the jar's
240 `*_trim` models, mirroring vanilla 26.3's own armour definitions.

Cases here drive the smithing table (slots 600 template, 601 base,
602 addition, 650 result) and assert the parsed result slot: piece id,
count 1, and the result stack's `components` SNBT carrying
`minecraft:trim` with the exact material and pattern. Taking the result
must leave the three input slots empty and consume template + addition.

Differentials that must stay empty:
  - wrong template (netherite upgrade instead of a trim template);
  - wrong addition (a stick provides no trim material);
  - non-armour base (a steel sword is not trimmable);
  - missing template (base + addition only).

Every carried trim combo (24 pieces x 10 materials = 240) is then given
with its `minecraft:trim` component by console command in batches and
read back from the parsed inventory slots (never by id alone).

SELFTEST=1 inverts the first smithing case's expected material
(`minecraft:iron` instead of the given gold), which MUST fail. This leg
runs before the banner-shield leg in tools/e2e.sh, so the inversion is
the first failure in a plain SELFTEST=1 run.

Called by tools/e2e.sh like tools/craft_banner.py. Exits 1 listing every
failure after running all cases.
"""
import json
import os
import subprocess
import sys

TEMPLATE_SLOT = 600
BASE_SLOT = 601
ADDITION_SLOT = 602
RESULT_SLOT = 650
SELFTEST = os.environ.get("SELFTEST", "0") == "1"

MATERIALS = ["bronze", "lapis_lazuli", "osmium", "refined_glowstone",
             "refined_obsidian", "steel"]
SLOTS = ["helmet", "chestplate", "leggings", "boots"]
TRIM_MATERIALS = ["quartz", "iron", "netherite", "redstone", "copper",
                  "gold", "emerald", "diamond", "lapis", "amethyst"]

# (piece, trim template item, addition item, trim material, trim pattern)
CASES = [
    ("mekanismtools:steel_helmet",
     "minecraft:coast_armor_trim_smithing_template",
     "minecraft:gold_ingot", "minecraft:gold", "minecraft:coast"),
    ("mekanismtools:bronze_chestplate",
     "minecraft:sentry_armor_trim_smithing_template",
     "minecraft:iron_ingot", "minecraft:iron", "minecraft:sentry"),
    ("mekanismtools:osmium_leggings",
     "minecraft:dune_armor_trim_smithing_template",
     "minecraft:diamond", "minecraft:diamond", "minecraft:dune"),
    ("mekanismtools:refined_obsidian_boots",
     "minecraft:eye_armor_trim_smithing_template",
     "minecraft:netherite_ingot", "minecraft:netherite", "minecraft:eye"),
    ("mekanismtools:lapis_lazuli_helmet",
     "minecraft:wild_armor_trim_smithing_template",
     "minecraft:amethyst_shard", "minecraft:amethyst", "minecraft:wild"),
    ("mekanismtools:refined_glowstone_chestplate",
     "minecraft:tide_armor_trim_smithing_template",
     "minecraft:copper_ingot", "minecraft:copper", "minecraft:tide"),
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
            if slot.get("item") == item and slot.get("slot", 999) < 100:
                return slot["slot"]
        raise SystemExit(f"missing ingredient {item} in the inventory")

    def result():
        stack = [s for s in slots() if s["slot"] == RESULT_SLOT]
        if not stack or not stack[0].get("item"):
            return None
        return stack[0]

    def input_items():
        return {s["slot"]: s.get("item") for s in slots()
                if s.get("slot") in (TEMPLATE_SLOT, BASE_SLOT, ADDITION_SLOT)}

    def place(item, target):
        slot = find(item)
        run("click-slot", str(slot))
        wait(1)
        run("click-slot", str(target))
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
        run("setblock", x, y, z, "minecraft:smithing_table")
        wait(2)
        print("debug tp:", run("command", f"tp @s {float(x) - 0.5} {y} {float(z) + 0.5}"))
        wait(3)
        run("command", "clear @s")
        for item in items:
            rc, so, se = try_run("give", item, "1")
            print(f"give {item}: rc={rc} {so.strip()[:160]}")
        wait(3)
        print("debug interact:", run("interact", x, y, z))
        wait(5)

    failures = []

    def smith_case(piece, template, addition, material, pattern, label):
        want_material = material
        if label == "steel_helmet/coast/gold" and SELFTEST:
            want_material = "minecraft:iron"
            print("SELFTEST: expecting the steel helmet trim material "
                  "minecraft:iron instead of the given "
                  f"{material} (must fail)")
        setup([piece, template, addition])
        for item in (piece, template, addition):
            if count(item) < 1:
                failures.append(f"{label}: {item} was not given "
                                f"(inventory count {count(item)})")
                return
        place(template, TEMPLATE_SLOT)
        place(piece, BASE_SLOT)
        place(addition, ADDITION_SLOT)
        got = result()
        print(f"{label} smithing result ->", json.dumps(got))
        if not got or got.get("item") != piece or got.get("count") != 1:
            failures.append(f"{label}: expected 1 {piece}, got {got}")
            return
        comps = got.get("components") or ""
        print(f"{label} result components: {comps}")
        for want, what in ((f'material:"{want_material}"', "trim material"),
                           (f'pattern:"{pattern}"', "trim pattern"),
                           ("minecraft:trim", "trim component key")):
            if want not in comps:
                failures.append(f"{label}: result components do not carry "
                                f"the {what} {want!r}: {comps!r}")
        run("click-slot", str(RESULT_SLOT))
        wait(5)
        inputs = input_items()
        print(f"input slots after taking the {label} result:", json.dumps(inputs))
        if any(inputs.values()):
            failures.append(f"input slots not empty after taking the "
                            f"{label} result: {inputs}")
        run("click-slot", "9")
        wait(3)
        counts = run("inventory").get("counts", {})
        print(f"inventory counts after {label}: " + json.dumps(
            {k: counts.get(k, 0) for k in (piece, template, addition)}))
        if counts.get(template, 0) != 0:
            failures.append(f"{label}: smithing did not consume the "
                            f"template {template}: {counts.get(template, 0)} left")
        if counts.get(addition, 0) != 0:
            failures.append(f"{label}: smithing did not consume the "
                            f"addition {addition}: {counts.get(addition, 0)} left")

    def empty_control(label, placements):
        items = []
        for item, _slot in placements:
            if item not in items:
                items.append(item)
        setup(items)
        for item, target in placements:
            place(item, target)
        got = result()
        print(f"{label} ->", json.dumps(got))
        if got is not None:
            failures.append(f"{label}: control crafted {got['item']} "
                            f"x{got.get('count')}")

    for piece, template, addition, material, pattern in CASES:
        smith_case(piece, template, addition, material, pattern,
                   f"{piece.split(':')[1]}/{pattern.split(':')[1]}/{material.split(':')[1]}")

    empty_control("wrong template (netherite upgrade, steel helmet + gold)",
                  [("minecraft:netherite_upgrade_smithing_template", TEMPLATE_SLOT),
                   ("mekanismtools:steel_helmet", BASE_SLOT),
                   ("minecraft:gold_ingot", ADDITION_SLOT)])
    empty_control("wrong addition (stick provides no trim material)",
                  [("minecraft:coast_armor_trim_smithing_template", TEMPLATE_SLOT),
                   ("mekanismtools:steel_helmet", BASE_SLOT),
                   ("minecraft:stick", ADDITION_SLOT)])
    empty_control("non-armour base (steel sword is not trimmable)",
                  [("minecraft:coast_armor_trim_smithing_template", TEMPLATE_SLOT),
                   ("mekanismtools:steel_sword", BASE_SLOT),
                   ("minecraft:gold_ingot", ADDITION_SLOT)])
    empty_control("missing template (steel helmet + gold only)",
                  [("mekanismtools:steel_helmet", BASE_SLOT),
                   ("minecraft:gold_ingot", ADDITION_SLOT)])

    # Every carried trim combo, give-accepted/readback in batches of 36.
    try:
        run("close")
    except SystemExit:
        pass
    wait(3)
    combos = [(f"{m}_{s}", t) for m in MATERIALS for s in SLOTS
              for t in TRIM_MATERIALS]
    assert len(combos) == 240
    readback = 0
    for start in range(0, len(combos), 36):
        batch = combos[start:start + 36]
        run("command", "clear @s")
        for piece, mat in batch:
            cmd = (f"give @s mekanismtools:{piece}"
                   f'[minecraft:trim={{material:"minecraft:{mat}",'
                   f'pattern:"minecraft:coast"}}] 1')
            rc, so, se = try_run("command", cmd)
            if rc != 0:
                failures.append(f"give trimmed {piece}/{mat} failed: {so} {se}")
        wait(6)
        inv = run("inventory")
        stacks = []
        for key in ("hotbar", "main"):
            stacks.extend(s for s in inv.get(key, []) if s.get("item"))
        have = {(s["item"], s.get("components") or "") for s in stacks}
        for piece, mat in batch:
            want_item = f"mekanismtools:{piece}"
            want_mat = f'material:"minecraft:{mat}"'
            hit = [c for (i, c) in have if i == want_item and want_mat in c
                   and 'pattern:"minecraft:coast"' in c]
            if hit:
                readback += 1
            else:
                failures.append(
                    f"trim readback {piece}/{mat}: no inventory stack of "
                    f"{want_item} carries {want_mat!r} "
                    f"(stacks: {sorted(i for i, _ in have if i == want_item)})")
        print(f"trim give batch {start // 36 + 1}: {len(batch)} combos given; "
              f"cumulative readback {readback}/{start + len(batch)}")
        run("command", "clear @s")
        wait(2)
    if readback != 240:
        failures.append(f"trim give/readback reached {readback}/240 combos")

    run("close")
    wait(3)
    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        raise SystemExit(1)
    print(
        "armour trim PASS: six smithing cases craft with the parsed "
        "minecraft:trim component (material + pattern verbatim) and "
        "template/addition consumed; wrong-template, wrong-addition, "
        "non-armour-base and missing-template controls stay empty; "
        "all 240 carried trim combos give-accepted and read back parsed"
    )


if __name__ == "__main__":
    main()
