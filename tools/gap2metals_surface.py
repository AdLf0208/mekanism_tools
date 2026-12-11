#!/usr/bin/env python3
"""Gap-2 remaining-metals surface census (read-only).

Reads the two DELIVERED packages (never the sibling port's tree as
build input) and, per metal (steel/bronze/refined_glowstone/
refined_obsidian), prints with provenance:

- parent `mekanism:ingot_<metal>` declaration present?
- `c:ingots/<metal>` tag values in the parent zip
- this port's pickaxe recipe present? (pattern/key/result)
- tools pickaxe `max_damage` + `repairable` stamps

Exit 0 when the census itself completes (verdicts are data, printed
per metal); a missing package or unreadable zip exits 1.
"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path("/home/adlf/Desktop/all_the_mods_10_rust_rewrite")
PARENT_PKG = ROOT / "ports/mekanism/mekanism.hmod"
TOOLS_PKG = ROOT / "ports/mekanismtools/mekanismtools.hmod"

METALS = {
    "steel": 500,
    "bronze": 375,
    "refined_glowstone": 384,
    "refined_obsidian": 4096,
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    for label, pkg in (("parent mekanism", PARENT_PKG), ("tools mekanismtools", TOOLS_PKG)):
        print(f"{label}: {pkg} size={pkg.stat().st_size} sha256={sha256(pkg)}")

    with zipfile.ZipFile(PARENT_PKG) as zp, zipfile.ZipFile(TOOLS_PKG) as zt:
        pnames = set(zp.namelist())
        tnames = set(zt.namelist())
        print(f"parent zip entries: {len(pnames)}")
        print(f"tools zip entries: {len(tnames)}")
        manifest = zp.read("horizon-mod.toml").decode()
        for line in manifest.splitlines():
            if line.strip().startswith(("id =", "version =", "horizon =", "api =")):
                print(f"parent manifest: {line.strip()}")
        tmanifest = zt.read("horizon-mod.toml").decode()
        for line in tmanifest.splitlines():
            if line.strip().startswith(("id =", "version =", "horizon =", "api =")):
                print(f"tools manifest: {line.strip()}")

        for metal, want_damage in METALS.items():
            print(f"\n-- metal {metal} (documented pickaxe max_damage {want_damage}) --")
            decl = f"data/mekanism/horizon/item/ingot_{metal}.json"
            if decl in pnames:
                print(f"PRESENT mekanism:ingot_{metal} declaration: {PARENT_PKG.name}!{decl} = {zp.read(decl).decode().strip()}")
            else:
                # any ingot-like entry mentioning the metal, for the census
                near = sorted(n for n in pnames if f"ingot_{metal}" in n or f"ingots/{metal}" in n)
                print(f"ABSENT  mekanism:ingot_{metal} declaration: {decl} missing; near matches={near}")
            tag = f"data/c/tags/item/ingots/{metal}.json"
            if tag in pnames:
                print(f"tag c:ingots/{metal}: {PARENT_PKG.name}!{tag} = {zp.read(tag).decode().strip()}")
            else:
                print(f"ABSENT  tag c:ingots/{metal}: {tag} missing in parent zip")

            # this port's recipes for the metal: count + pickaxe recipe
            recipes = sorted(n for n in tnames if f"/recipe/{metal}/" in n and n.endswith(".json"))
            print(f"tools recipes under recipe/{metal}/: {len(recipes)}")
            pick = [r for r in recipes if r.endswith("tools/pickaxe.json")]
            if pick:
                for rel in pick:
                    doc = json.loads(zt.read(rel))
                    print(f"PRESENT tools pickaxe recipe {rel}: pattern={doc.get('pattern')} key={doc.get('key')} result={doc.get('result')} type={doc.get('type')}")
            else:
                print(f"ABSENT  tools pickaxe recipe for {metal}: no *recipe/{metal}/tools/pickaxe.json")

            pdecl = f"data/mekanismtools/horizon/item/{metal}_pickaxe.json"
            if pdecl in tnames:
                doc = json.loads(zt.read(pdecl))
                comps = doc.get("components", {})
                print(f"tools {metal}_pickaxe declaration: minecraft:max_damage={comps.get('minecraft:max_damage')} (documented {want_damage}, match={comps.get('minecraft:max_damage') == want_damage}) minecraft:repairable={comps.get('minecraft:repairable')}")
            else:
                print(f"ABSENT  tools {metal}_pickaxe declaration: {pdecl} missing")

            parent_present = decl in pnames
            tag_vals = zp.read(tag).decode().strip() if tag in pnames else "missing"
            member = f"mekanism:ingot_{metal}" in tag_vals
            print(f"VERDICT {metal}: parent_ingot={'PRESENT' if parent_present else 'ABSENT'} tag_member={member} -> {'CRAFTABLE' if (parent_present and member and pick) else 'blocked(parent-symbol: mekanism:ingot_' + metal + ')'}")

    print("\nSURFACE census complete (per-metal verdicts above)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
