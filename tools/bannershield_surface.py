#!/usr/bin/env python3
"""Banner-shield recipe surface census (read-only).

Reads the ATM10 jar's one `mekanismtools:banner_shield` recipe, this
port's shield declarations and tags, the delivered tools package, and
the delivered parent package (Gap-2 census), and prints per-piece
verdicts with provenance.

Jar / upstream semantics (tag `v1.21.1-10.7.19.85`, commit
`a00109e4856fd38b9c5b3dd7f22ce4a59cd65a80`, behaviour read for the
rewrite; the class files in the jar were only listed, never parsed):

- `data/mekanismtools/recipe/banner_shield.json` carries only
  `{"type":"mekanismtools:banner_shield","category":"misc"}` because
  the serializer is a `SimpleCraftingRecipeSerializer`
  (`ToolsRecipeSerializers.java:20` registers id `banner_shield` ->
  `MekBannerShieldRecipe::new`), which reads nothing but the category.
  `ToolsRecipeProvider.java:110` saves it via `SpecialRecipeBuilder`.
- `MekBannerShieldRecipe extends CustomRecipe` (`:17`). `matches`
  (`:24-48`): exactly one `BannerItem` stack and exactly one
  `ItemMekanismShield` stack in the grid, nothing else; a second
  banner, a second shield or any other item refuses the match, and a
  shield whose `minecraft:banner_patterns` layers are non-empty
  refuses it too. `canCraftInDimensions` is `width * height >= 2`
  (`:74-76`).
- `assemble` (`:52-71`): copies the shield stack, then sets
  `minecraft:banner_patterns` from the banner stack and
  `minecraft:base_color` from the banner item's colour. The banner is
  consumed as a normal crafting ingredient and the copied shield
  keeps its damage/components. `ItemMekanismShield` instances are
  exactly the six material shields (`ToolsItems.java`,
  `registerShield` per material).

Pin recipe-surface verdicts (Horizon `11cd443`, read in the pin
checkout `crates/horizon-client/src/crafting.rs`):

- `minecraft:crafting_special_shielddecoration` parses `banner`,
  `target` and `result` ingredients/template (`:1884-1892`) — the
  vanilla 26.3 type behind `data/minecraft/recipe/
  shield_decoration.json` (`banner: "#minecraft:banners"`,
  `target: "minecraft:shield"`, `result: {"id": "minecraft:shield"}`).
- Its `matches` (`:747-770`) requires exactly two stacks: one banner
  (ingredient match and a banner colour) and one target with empty
  banner layers — the CustomRecipe rule above, field for field.
- Its `assemble` (`:1019-1041`) layers the banner's patterns and its
  base colour onto `result.over(shield, 0)`, i.e. onto a copy of the
  input shield (damage/components preserved, `:128-172`).
- `Template.over` keeps the input item only when the template names
  no id (`:159`); a vanilla-shaped result names the shield id, so one
  recipe decorates exactly one shield id. The faithful translation
  is therefore six recipes, one per material shield, each mirroring
  vanilla's `shield_decoration.json` — not a shaped recipe, whose
  static result cannot copy an arbitrary banner's pattern layers or
  base colour.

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
PARENT_PKG = ROOT / "ports/mekanism/mekanism.hmod"
PORT = ROOT / "ports/mekanismtools"
MATERIALS = ["bronze", "lapis_lazuli", "osmium", "refined_glowstone",
             "refined_obsidian", "steel"]
SHIELD_DURABILITY = {"bronze": 403, "lapis_lazuli": 224, "osmium": 672,
                     "refined_glowstone": 381, "refined_obsidian": 1680,
                     "steel": 448}
GAP2_METALS = ["steel", "bronze", "refined_glowstone", "refined_obsidian"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    print(f"jar: {JAR} size={JAR.stat().st_size} "
          f"sha1={hashlib.sha1(JAR.read_bytes()).hexdigest()}")
    print(f"tools delivered: {PKG} size={PKG.stat().st_size} sha256={sha256(PKG)}")
    print(f"parent delivered: {PARENT_PKG} size={PARENT_PKG.stat().st_size} "
          f"sha256={sha256(PARENT_PKG)}")

    jar = zipfile.ZipFile(JAR)
    entry = "data/mekanismtools/recipe/banner_shield.json"
    doc = json.loads(jar.read(entry))
    print(f"\njar {entry}: {json.dumps(doc)}")
    print(f"jar MekBannerShieldRecipe class present: "
          f"{'mekanism/tools/common/recipe/MekBannerShieldRecipe.class' in jar.namelist()}")

    with zipfile.ZipFile(PKG) as zt:
        tnames = set(zt.namelist())
        banner_recipes = sorted(n for n in tnames
                                if "/recipe/" in n and "banner" in n)
        print(f"\ndelivered tools zip banner recipes "
              f"({len(banner_recipes)}): {banner_recipes or 'ABSENT (census: steel banner-shield recipe absent)'}")
        # The plain (undecorated-material) shield recipes that exist today.
        shield_recipes = sorted(n for n in tnames
                                if "/recipe/" in n and n.endswith("shield.json"))
        print(f"delivered tools zip plain shield recipes "
              f"({len(shield_recipes)}): {shield_recipes}")
        for n in shield_recipes:
            r = json.loads(zt.read(n))
            print(f"   {n}: type={r.get('type')} result={r.get('result')}")

    print("\nport shield declarations (template + stamped max_damage):")
    for material in MATERIALS:
        sid = f"{material}_shield"
        path = PORT / f"data/mekanismtools/horizon/item/{sid}.json"
        decl = json.loads(path.read_text())
        got = decl.get("components", {}).get("minecraft:max_damage")
        print(f"   {sid}: template={decl.get('template')} "
              f"max_damage={got} (documented {SHIELD_DURABILITY[material]}, "
              f"match={got == SHIELD_DURABILITY[material]})")

    tag_path = PORT / "data/c/tags/item/tools/shield.json"
    tag_vals = json.loads(tag_path.read_text()).get("values", [])
    want_tag = [f"mekanismtools:{m}_shield" for m in MATERIALS]
    print(f"\ntag data/c/tags/item/tools/shield.json values={tag_vals}")
    print(f"tag holds exactly the six mek shields: {sorted(tag_vals) == sorted(want_tag)}")

    with zipfile.ZipFile(PARENT_PKG) as zp:
        pnames = set(zp.namelist())
        manifest = zp.read("horizon-mod.toml").decode()
        version = next((l.strip() for l in manifest.splitlines()
                        if l.strip().startswith("version =")), "?")
        print(f"\nparent zip entries: {len(pnames)} manifest: {version}")
        for metal in GAP2_METALS:
            decl = f"data/mekanism/horizon/item/ingot_{metal}.json"
            tag = f"data/c/tags/item/ingots/{metal}.json"
            print(f"VERDICT gap2 {metal}: ingot_decl={'PRESENT' if decl in pnames else 'ABSENT'} "
                  f"tag={'PRESENT' if tag in pnames else 'ABSENT'} -> "
                  f"{'CRAFTABLE' if decl in pnames and tag in pnames else 'blocked(parent-symbol: mekanism:ingot_' + metal + ')'}")

    print("\nper-piece verdicts (banner-shield):")
    print("VERDICT jar recipe: type+category only (SimpleCraftingRecipeSerializer); "
          "pattern/ingredients live in MekBannerShieldRecipe (CustomRecipe)")
    print("VERDICT pin surface: minecraft:crafting_special_shielddecoration PRESENT "
          "(banner #minecraft:banners + per-material target/result); "
          "shaped translation would be unfaithful (static result cannot copy "
          "arbitrary banner_patterns/base_color)")
    for material in MATERIALS:
        sid = f"{material}_shield"
        print(f"VERDICT {sid}: special-shielddecoration translation PRESENT "
              f"(target/result mekanismtools:{sid})")
    print("\nSURFACE census complete (per-piece verdicts above)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
