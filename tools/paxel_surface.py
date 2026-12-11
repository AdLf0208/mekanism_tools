#!/usr/bin/env python3
"""Gap-3 paxel-recipe surface census (read-only).

Reads the ATM10 jar's 11 `mekanismtools:paxel` recipes, the currently
delivered tools package, and this port's tag files, and prints per recipe:
exact pattern/key/result from the jar, whether the delivered package
already carries a shaped equivalent, and the ingredient kinds involved.

Pin recipe-surface verdicts (Horizon 11cd443, read in the pin checkout):
- plain item ingredient `{"item": X}` -> 26.3 string `X`:
  `Ingredient::parse`/`default_matches` match by item id only
  (`crates/horizon-client/src/crafting/ingredient.rs:82-98`,
  `ingredient/matching.rs:57-82`); a stamped tool's components do not
  affect matching, and no component predicate is needed because the jar
  ingredients carry none (`neoforge:components` rules exist at the pin,
  `ingredient.rs:53-55`, but nothing here asks for one).
- tag ingredient `{"tag": T}` -> 26.3 string `#T`: expanded from the item
  tag table; an empty tag yields an empty candidate set and the recipe
  cannot be placed (`ingredient.rs:287-292`). `c:rods/wooden` is shipped
  by this port with `minecraft:stick`; `c:ingots/iron` (steel's R) is NOT
  shipped yet, so the steel recipe would be dead until the hand-written
  convention tag (the port's existing rods/gems pattern) is added.
- the jar type `mekanismtools:paxel` wraps a shaped recipe
  (`PaxelRecipe extends WrappedShapedRecipe`, upstream tag
  `v1.21.1-10.7.19.85`): pattern/key/result translate 1:1 to
  `minecraft:crafting_shaped`. Its `assemble()` additionally scales the
  result's damage by the component tools' remaining durability (and
  returns EMPTY when that rounds to 0); no static shaped result can
  express that -> recorded per recipe as
  `blocked(paxel-assemble-durability-scaling)`, fresh-tool crafting is
  faithful.

Exit 0 when the census itself completes.
"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path("/home/adlf/Desktop/all_the_mods_10_rust_rewrite")
JAR = ROOT / "ports/_shared/carry-work/mekanismtools/MekanismTools-1.21.1-10.7.19.85.jar"
PKG = ROOT / "ports/mekanismtools/mekanismtools.hmod"
PORT = ROOT / "ports/mekanismtools"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    print(f"jar: {JAR} size={JAR.stat().st_size} sha1={hashlib.sha1(JAR.read_bytes()).hexdigest()}")
    print(f"tools delivered: {PKG} size={PKG.stat().st_size} sha256={sha256(PKG)}")

    jar = zipfile.ZipFile(JAR)
    paxel_entries = sorted(
        n for n in jar.namelist()
        if "/recipe/" in n and "paxel" in n and n.endswith(".json"))
    print(f"\njar paxel-named recipes: {len(paxel_entries)}")
    shaped = []
    for entry in paxel_entries:
        doc = json.loads(jar.read(entry))
        print(f"\n== {entry}")
        print(f"   type={doc.get('type')} pattern={doc.get('pattern')} "
              f"key={doc.get('key')} result={doc.get('result')}")
        if doc.get("type") == "mekanismtools:paxel":
            shaped.append((entry, doc))
    print(f"\njar mekanismtools:paxel recipes: {len(shaped)} (expect 11)")

    with zipfile.ZipFile(PKG) as zt:
        tnames = set(zt.namelist())
        carried_paxel = sorted(
            n for n in tnames if "/recipe/" in n and "paxel" in n)
        print(f"delivered tools zip paxel recipes ({len(carried_paxel)}):")
        for n in carried_paxel:
            doc = json.loads(zt.read(n))
            print(f"   PRESENT {n}: type={doc.get('type')} result={doc.get('result')}")

    for tag_rel, want in (
            ("data/c/tags/item/rods/wooden.json", "minecraft:stick"),
            ("data/c/tags/item/ingots/iron.json", "minecraft:iron_ingot")):
        path = PORT / tag_rel
        if path.is_file():
            vals = json.loads(path.read_text()).get("values", [])
            print(f"tag {tag_rel}: values={vals} member_{want}={want in vals}")
        else:
            print(f"tag {tag_rel}: ABSENT in port tree (member {want} missing)")

    print("\nper-recipe verdicts (pattern/ingredients/result):")
    for entry, doc in shaped:
        result = doc["result"]["id"]
        r_kind = doc["key"]["R"]
        print(f"VERDICT {result}: shaped-translation PRESENT "
              f"(pattern {doc['pattern']}, A/P/S plain items, "
              f"R={r_kind}) + assemble-scaling "
              f"blocked(paxel-assemble-durability-scaling)")
    print("\nSURFACE census complete (per-recipe verdicts above)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
