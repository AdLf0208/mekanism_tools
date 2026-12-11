#!/usr/bin/env python3
"""Surface census for the osmium cross-mod slice (read-only).

Reads the two DELIVERED packages (never the sibling port's tree as build
input) and prints, with file:line-style provenance, everything the slice
depends on:

- sha256 + size of `ports/mekanism/mekanism.hmod` (parent, sibling read-only)
  and `ports/mekanismtools/mekanismtools.hmod` (this port);
- inside the parent zip: the `mekanism:ingot_osmium` item declaration, the
  `c:ingots/osmium` item-tag file, and the manifest pins;
- inside this port's zip: the 10 osmium shaped recipes (id, pattern, key,
  result) and the `repairable`/`max_damage` stamps on the 11 osmium item
  declarations;
- whether the parent-only launcher export already on disk
  (`~/.cache/horizon-e2e/11cd443/mekanism`) packages a manifest byte-identical
  to the parent's delivered one (its provenance for the parent-only leg).

Prints a verdict line per required surface symbol. Exit 0 iff every required
surface is present in the delivered bytes.
"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path("/home/adlf/Desktop/all_the_mods_10_rust_rewrite")
PARENT_PKG = ROOT / "ports/mekanism/mekanism.hmod"
TOOLS_PKG = ROOT / "ports/mekanismtools/mekanismtools.hmod"
PARENT_SRC_MANIFEST = ROOT / "ports/mekanism/horizon-mod.toml"
PARENT_EXPORT = Path.home() / ".cache/horizon-e2e/11cd443/mekanism"

OSMIUM_RECIPES = [
    "data/mekanismtools/recipe/osmium/armor/boots.json",
    "data/mekanismtools/recipe/osmium/armor/chestplate.json",
    "data/mekanismtools/recipe/osmium/armor/helmet.json",
    "data/mekanismtools/recipe/osmium/armor/leggings.json",
    "data/mekanismtools/recipe/osmium/shield.json",
    "data/mekanismtools/recipe/osmium/tools/axe.json",
    "data/mekanismtools/recipe/osmium/tools/hoe.json",
    "data/mekanismtools/recipe/osmium/tools/pickaxe.json",
    "data/mekanismtools/recipe/osmium/tools/shovel.json",
    "data/mekanismtools/recipe/osmium/tools/sword.json",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ok = True

    def verdict(symbol: str, present: bool, detail: str) -> None:
        nonlocal ok
        ok = ok and present
        print(f"{'PRESENT' if present else 'ABSENT '} {symbol}: {detail}")

    for label, pkg in (("parent mekanism", PARENT_PKG), ("tools mekanismtools", TOOLS_PKG)):
        print(f"{label}: {pkg} size={pkg.stat().st_size} sha256={sha256(pkg)}")

    with zipfile.ZipFile(PARENT_PKG) as z:
        names = set(z.namelist())
        print(f"parent zip entries: {len(names)}")
        decl = "data/mekanism/horizon/item/ingot_osmium.json"
        verdict("mekanism:ingot_osmium declaration", decl in names,
                f"{PARENT_PKG.name}!{decl} = {z.read(decl).decode().strip() if decl in names else 'missing'}")
        tag = "data/c/tags/item/ingots/osmium.json"
        verdict("c:ingots/osmium membership", tag in names and "mekanism:ingot_osmium" in (z.read(tag).decode() if tag in names else ""),
                f"{PARENT_PKG.name}!{tag} = {z.read(tag).decode().strip() if tag in names else 'missing'}")
        manifest = z.read("horizon-mod.toml").decode()
        verdict("parent manifest pin 11cd443", "11cd4438f756aa5ed1fb90802dfde0cf7a9e38be" in manifest,
                "horizon-mod.toml in parent zip names horizon=11cd4438f756aa5ed1fb90802dfde0cf7a9e38be")
        same = manifest.encode() == PARENT_SRC_MANIFEST.read_bytes()
        print(f"parent zip manifest == ports/mekanism/horizon-mod.toml: {same}")

    with zipfile.ZipFile(TOOLS_PKG) as z:
        names = set(z.namelist())
        print(f"tools zip entries: {len(names)}")
        found = 0
        for rel in OSMIUM_RECIPES:
            if rel not in names:
                verdict(f"recipe {rel}", False, "missing from tools zip")
                continue
            doc = json.loads(z.read(rel))
            found += 1
            print(f"recipe {rel}: pattern={doc.get('pattern')} key.I={doc.get('key', {}).get('I')} "
                  f"result={doc.get('result')} type={doc.get('type')}")
        verdict("10 osmium shaped recipes", found == 10, f"{found}/10 present in tools zip")
        decl = "data/mekanismtools/horizon/item/osmium_pickaxe.json"
        doc = json.loads(z.read(decl))
        comps = doc.get("components", {})
        rep = comps.get("minecraft:repairable")
        verdict("osmium_pickaxe repairable stamp", rep == {"items": "#c:ingots/osmium"},
                f"{decl} minecraft:repairable={rep}")
        verdict("osmium_pickaxe max_damage stamp", comps.get("minecraft:max_damage") == 1024,
                f"{decl} minecraft:max_damage={comps.get('minecraft:max_damage')}")
        stamped = 0
        for rel in sorted(n for n in names if n.startswith("data/mekanismtools/horizon/item/osmium_")):
            doc = json.loads(z.read(rel))
            if doc.get("components", {}).get("minecraft:repairable") == {"items": "#c:ingots/osmium"}:
                stamped += 1
        print(f"osmium declarations with repairable=#c:ingots/osmium: {stamped} (expect 11: 5 tools + 4 armour + shield + paxel)")

    exp_manifest = PARENT_EXPORT / "horizon-native-mods/mekanism/horizon-mod.toml"
    if exp_manifest.is_file():
        same = exp_manifest.read_bytes() == PARENT_SRC_MANIFEST.read_bytes()
        verdict("parent-only export manifest matches delivered parent",
                same, f"{exp_manifest} byte-identical to ports/mekanism/horizon-mod.toml: {same}")
        record = PARENT_EXPORT / "native-mods.json"
        if record.is_file():
            print(f"parent-only export native-mods.json: {record.read_text().strip()[:400]}")
    else:
        print(f"parent-only export manifest missing: {exp_manifest}")

    print(f"SURFACE verdict: {'all present' if ok else 'MISSING - blocked(parent-symbol)'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
