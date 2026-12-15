#!/usr/bin/env python3
"""Armour-trim surface census (read-only).

Reads, with provenance:
  - the pack jar's trim inventory (models, override predicates, textures,
    smithing recipes, tags);
  - this port's delivered package (trim definitions/models present?);
  - the 26.3 prepared resources' palette/select scheme (vanilla item
    definition, trim model, paletted-permutations atlas, trim materials,
    generic smithing_trim recipes, trimmable_armor tag);
  - the sibling parent's DELIVERED package only (sha + Gap-2 ingot census;
    the sibling tree is never read as build input).

Exit 0 when the census completes; verdicts are printed per piece.
"""
import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path("/home/adlf/Desktop/all_the_mods_10_rust_rewrite")
JAR = ROOT / "ports/_shared/licence-cache/MekanismTools-1.21.1-10.7.19.85.jar"
RES = Path("/home/adlf/Desktop/horizon/.local/horizon-client/26.3")
PORT = ROOT / "ports/mekanismtools"
PKG = PORT / "mekanismtools.hmod"
PARENT_PKG = ROOT / "ports/mekanism/mekanism.hmod"

MATERIALS = ["bronze", "lapis_lazuli", "osmium", "refined_glowstone",
             "refined_obsidian", "steel"]
SLOTS = ["helmet", "chestplate", "leggings", "boots"]
# The jar's trim_type override order (predicate 0.1..1.0).
TRIM_MATERIALS = ["quartz", "iron", "netherite", "redstone", "copper",
                  "gold", "emerald", "diamond", "lapis", "amethyst"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    print(f"jar: {JAR} size={JAR.stat().st_size}")
    with zipfile.ZipFile(JAR) as z:
        names = set(z.namelist())
        trim_models = sorted(n for n in names if n.endswith("_trim.json")
                             and n.startswith("assets/mekanismtools/models/item/"))
        print(f"jar *_trim models: {len(trim_models)} (claim 240: "
              f"{'VERIFIED' if len(trim_models) == 240 else 'MISMATCH'})")
        by_material = Counter()
        by_piece = Counter()
        bad = []
        for n in trim_models:
            stem = Path(n).name[:-len("_trim.json")]
            piece, _, mat = stem.rpartition("_")
            by_material[mat] += 1
            by_piece[piece] += 1
            doc = json.loads(z.read(n))
            want_layer1 = f"minecraft:trims/items/{piece.split('_')[-1]}_trim_{mat}"
            want_layer0 = f"mekanismtools:item/{'_'.join(piece.split('_')[:-1])}/{piece.split('_')[-1]}"
            if doc.get("parent") != "minecraft:item/generated" or \
                    doc.get("textures", {}).get("layer1") != want_layer1 or \
                    doc.get("textures", {}).get("layer0") != want_layer0:
                bad.append((n, doc))
        print(f"jar trim models by trim material: {dict(sorted(by_material.items()))}")
        print(f"jar trim models: {len(by_piece)} pieces x "
              f"{sorted(set(by_piece.values()))} materials each; "
              f"nonconforming models: {bad[:3] if bad else 'none'}")
        # Sample + override order per piece.
        for piece in ("steel_helmet", "lapis_lazuli_boots"):
            doc = json.loads(z.read(
                f"assets/mekanismtools/models/item/{piece}.json"))
            seq = [(o["predicate"]["minecraft:trim_type"],
                    o["model"].rsplit("_", 2)[-2]) for o in doc.get("overrides", [])]
            print(f"jar {piece}.json overrides (trim_type, material): {seq}")
            print(f"  layer0 texture: {doc['textures']['layer0']}")
        # Smithing recipes in the jar.
        smith = []
        for n in sorted(names):
            if n.startswith("data/mekanismtools/recipe/") and n.endswith(".json"):
                doc = json.loads(z.read(n))
                if "smithing" in doc.get("type", ""):
                    smith.append((n, doc))
        print(f"jar smithing recipes: {len(smith)} "
              f"(trim recipes are vanilla-generic, none is jar-specific "
              f"except the netherite paxel):")
        for n, doc in smith:
            print(f"  {n}: type={doc['type']} template={doc.get('template')} "
                  f"base={doc.get('base')} addition={doc.get('addition')} "
                  f"result={doc.get('result')}")
        # Tags the jar ships for armour slots.
        for slot, tag in (("helmet", "head_armor"), ("chestplate", "chest_armor"),
                          ("leggings", "leg_armor"), ("boots", "foot_armor")):
            doc = json.loads(z.read(f"data/minecraft/tags/item/{tag}.json"))
            mine = [v for v in doc.get("values", []) if v.startswith("mekanismtools:")]
            print(f"jar tag minecraft:{tag}: {len(mine)} mekanismtools pieces {mine}")
        trim_pngs = [n for n in names if n.endswith("_trim.png")]
        print(f"jar *_trim.png textures: {len(trim_pngs)} (layer1 sprites are "
              f"vanilla palette permutations, not jar files)")

    print(f"\ntools delivered: {PKG} size={PKG.stat().st_size} sha256={sha256(PKG)}")
    with zipfile.ZipFile(PKG) as zp:
        pnames = set(zp.namelist())
        trim_in_pkg = sorted(n for n in pnames if "_trim" in n)
        selects = 0
        for slot in SLOTS:
            for mat in MATERIALS:
                doc = json.loads(zp.read(
                    f"assets/mekanismtools/items/{mat}_{slot}.json"))
                if doc.get("model", {}).get("type") == "minecraft:select":
                    selects += 1
        manifest = zp.read("horizon-mod.toml").decode()
        version = [l.strip() for l in manifest.splitlines()
                   if l.strip().startswith("version =")][0]
        print(f"tools manifest: {version}; entries={len(pnames)}")
        print(f"tools zip *_trim entries: {len(trim_in_pkg)}; armour item "
              f"definitions with minecraft:select on trim_material: {selects}/24")

    print(f"\n26.3 prepared scheme ({RES}):")
    vdef = json.loads((RES / "assets/minecraft/items/diamond_chestplate.json").read_text())
    cases = vdef["model"]["cases"]
    print(f"vanilla diamond_chestplate definition: type={vdef['model']['type']} "
          f"property={vdef['model']['property']} cases={len(cases)} "
          f"when={[c['when'] for c in cases]}")
    print(f"  fallback: {vdef['model']['fallback']}")
    tmodel = json.loads((RES / "assets/minecraft/models/item/"
                         "diamond_chestplate_quartz_trim.json").read_text())
    print(f"vanilla diamond_chestplate_quartz_trim model: {tmodel}")
    atlas = json.loads((RES / "assets/minecraft/atlases/items.json").read_text())
    for src in atlas["sources"]:
        if src.get("type") == "minecraft:paletted_permutations":
            print(f"atlas paletted_permutations: palette_key={src['palette_key']} "
                  f"permutations={sorted(src['permutations'])} "
                  f"textures={src['textures']}")
    trim_mats = json.loads((RES / "data/minecraft/tags/item/trim_materials.json").read_text())
    print(f"trim_materials tag values: {trim_mats['values']}")
    trimmable = json.loads((RES / "data/minecraft/tags/item/trimmable_armor.json").read_text())
    print(f"trimmable_armor tag: {trimmable['values']} (our 24 pieces enter via "
          f"the jar-carried head/chest/leg/foot_armor values above)")
    smith_recipes = []
    for p in sorted((RES / "data/minecraft/recipe").glob("*.json")):
        doc = json.loads(p.read_text())
        if doc.get("type") == "minecraft:smithing_trim":
            smith_recipes.append(doc)
    print(f"vanilla smithing_trim recipes: {len(smith_recipes)}; sample: "
          f"{smith_recipes[0] if smith_recipes else None}")
    print(f"trim_material registry files: "
          f"{sorted(p.stem for p in (RES / 'data/minecraft/trim_material').glob('*.json'))}")
    print(f"trim_pattern registry files: "
          f"{len(list((RES / 'data/minecraft/trim_pattern').glob('*.json')))} patterns")

    print(f"\nparent delivered (read-only): {PARENT_PKG} size={PARENT_PKG.stat().st_size} "
          f"sha256={sha256(PARENT_PKG)}")
    with zipfile.ZipFile(PARENT_PKG) as zp:
        pnames = set(zp.namelist())
        manifest = zp.read("horizon-mod.toml").decode()
        print("parent manifest: " + "; ".join(
            l.strip() for l in manifest.splitlines()
            if l.strip().startswith(("version =", "horizon ="))))
        print(f"parent entries: {len(pnames)}")
        for metal in ("steel", "bronze", "refined_glowstone", "refined_obsidian"):
            decl = f"data/mekanism/horizon/item/ingot_{metal}.json"
            tag = f"data/c/tags/item/ingots/{metal}.json"
            print(f"Gap2 {metal}: ingot declaration "
                  f"{'PRESENT' if decl in pnames else 'ABSENT'}, "
                  f"c:ingots/{metal} tag {'PRESENT' if tag in pnames else 'ABSENT'}"
                  f" -> blocked(parent-symbol: mekanism:ingot_{metal})"
                  if decl not in pnames else "PRESENT")

    print("\nSURFACE census complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
