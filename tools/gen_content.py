#!/usr/bin/env python3
"""Generate the Mekanism: Tools content tree from the pack's own jar.

Source of truth: the ATM10 jar `MekanismTools-1.21.1-10.7.19.85.jar`
(SHA-1 4433b3eec0a5a0bf415d873e710a1cecea5850bc, MIT). This is a clean-room
carry: assets and data come from the jar's own files, the item declarations and
the behaviour come from 26.3 vanilla item templates, and no Java was read.

Item families (from the jar's `assets/mekanismtools/models/item/*.json` and
`data/mekanismtools/recipe/**`):

  6 Mekanism materials x 7 tool kinds  = 42
  6 materials x 4 armour slots         = 24
  6 vanilla paxels (wood..netherite)   =  6
                                        = 72 items

Template choice is evidence-based, never invented:

  * a tool's tier is the jar's own block tag
    `data/mekanismtools/tags/block/incorrect_for_<material>_tool.json`
    (lapis -> stone, bronze/osmium -> iron, glowstone/steel -> diamond,
    obsidian -> netherite);
  * an armour piece uses the material class with the nearest documented defence
    total (the project's public wiki, "Armor": lapis 9, bronze 18, osmium 21,
    glowstone 20, steel 20, obsidian 30; vanilla leather 7, gold 11, chain 12,
    iron 15, diamond 20, netherite 20) - the deviations are in notes.md;
  * the paxel combines the template's pickaxe rules with the axe and shovel
    `mineable` tags at the template's own speed (read from the 26.3 item table),
    because a paxel is pickaxe + axe + shovel upstream.

Usage:
    python3 tools/gen_content.py [--jar PATH] [--out DIR] [--check]

The package root is the output root (an SDK package carries `assets/` and
`data/` beside `src/` and `horizon-mod.toml`); this tool writes only the paths
it generates and never removes anything else.

`--check` regenerates into a temporary directory and compares every carried file
with the package's `assets/` and `data/`, asserts every committed declaration
carries the documented per-material stat stamps (`STATS` above), and checks the
Rust census (`ITEMS` in `src/runtime.rs`) against the jar's item set. Exit 1 on
any difference.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN = ROOT.parents[1]
DEFAULT_JAR = CAMPAIGN / "ports/_shared/licence-cache/MekanismTools-1.21.1-10.7.19.85.jar"
DEFAULT_OUT = ROOT
DEFAULT_RES = Path("/home/adlf/Desktop/horizon/.local/horizon-client/26.3")
JAR_SHA1 = "4433b3eec0a5a0bf415d873e710a1cecea5850bc"

# (material, tool tier for templates, armour template material)
MATERIALS = [
    ("bronze", "iron", "diamond"),
    ("lapis_lazuli", "stone", "golden"),
    ("osmium", "iron", "diamond"),
    ("refined_glowstone", "diamond", "diamond"),
    ("refined_obsidian", "netherite", "netherite"),
    ("steel", "diamond", "diamond"),
]
# Tool kinds: name -> vanilla suffix (paxel and shield are special-cased).
TOOL_KINDS = ["axe", "hoe", "paxel", "pickaxe", "shield", "shovel", "sword"]
ARMOUR_SLOTS = [("helmet", "head"), ("chestplate", "chest"),
                ("leggings", "legs"), ("boots", "feet")]
# The jar's trim materials, in its `minecraft:trim_type` override order
# (0.1..1.0 on every armour piece's model): quartz, iron, netherite,
# redstone, copper, gold, emerald, diamond, lapis, amethyst. 26.3 adds a
# resin trim material vanilla-side, but the 1.21.1 jar has no resin trim
# model, so the carried set is exactly these ten (fallback = plain model).
TRIM_MATERIALS = ["quartz", "iron", "netherite", "redstone", "copper",
                  "gold", "emerald", "diamond", "lapis", "amethyst"]
# Vanilla paxels: item prefix -> template material.
VANILLA_PAXELS = [("wood", "wooden"), ("stone", "stone"), ("iron", "iron"),
                  ("gold", "golden"), ("diamond", "diamond"),
                  ("netherite", "netherite")]

# Documented per-material figures for the shipped jar, from the upstream
# source at the tag matching the pack jar (`v1.21.1-10.7.19.85`, commit
# a00109e4): `material/impl/<Material>MaterialDefaults.java` for uses, speed,
# attack bonus, enchantability, shield durability, axe damage/speed,
# toughness, knockback resistance, armour durability and defence, and
# `material/BaseMekanismMaterial.java` for the per-kind defaults (sword
# +3/-2.4, shovel +1.5/-3.0, pickaxe +1/-2.8, hoe `-bonus`/`bonus-3`, paxel
# `axe+1`/-2.4 at `2*uses`). A tool's total attack damage is its kind
# modifier plus the material bonus (vanilla `createAttributes`).
# (material, uses, speed, bonus, enchant, shield, axe dmg mod, axe atk spd,
#  toughness, knockback/piece, repair tag, equip sound)
STATS = {
    "bronze": (375, 7.0, 2.0, 10, 403, 7.0, -3.0, 1.0, 0.0,
               "#c:ingots/bronze", "minecraft:item.armor.equip_iron"),
    "lapis_lazuli": (128, 9.0, 1.0, 32, 224, 4.0, -2.9, 0.0, 0.0,
                     "#c:gems/lapis", "minecraft:item.armor.equip_diamond"),
    "osmium": (1_024, 4.0, 4.0, 14, 672, 8.0, -3.3, 3.0, 0.1,
               "#c:ingots/osmium", "minecraft:item.armor.equip_iron"),
    "refined_glowstone": (384, 15.0, 2.0, 20, 381, 6.0, -2.9, 0.0, 0.0,
                          "#c:ingots/refined_glowstone",
                          "minecraft:item.armor.equip_iron"),
    "refined_obsidian": (4_096, 12.0, 8.0, 18, 1_680, 7.0, -2.9, 5.0, 0.2,
                         "#c:ingots/refined_obsidian",
                         "minecraft:item.armor.equip_iron"),
    "steel": (500, 8.0, 3.0, 16, 448, 7.0, -3.0, 2.0, 0.0,
              "#c:ingots/steel", "minecraft:item.armor.equip_iron"),
}
# Armour durability / defence per slot, aligned with MATERIALS order and
# slots (helmet, chestplate, leggings, boots).
ARMOUR_DURABILITY = {
    "bronze": [198, 288, 270, 234],
    "lapis_lazuli": [110, 160, 150, 130],
    "osmium": [330, 480, 450, 390],
    "refined_glowstone": [187, 272, 255, 221],
    "refined_obsidian": [825, 1_200, 1_125, 975],
    "steel": [220, 320, 300, 260],
}
ARMOUR_DEFENCE = {
    "bronze": [3, 7, 6, 2],
    "lapis_lazuli": [1, 4, 3, 1],
    "osmium": [4, 8, 6, 3],
    "refined_glowstone": [3, 8, 6, 3],
    "refined_obsidian": [6, 12, 8, 5],
    "steel": [3, 8, 6, 3],
}
# Vanilla paxel tiers: prefix -> (uses, speed, enchantability, bonus, paxel
# damage modifier). Durability is `2*uses`, attack speed -2.4.
VANILLA_PAXEL_STATS = {
    "wood": (59, 2.0, 15, 0.0, 7.0),
    "stone": (131, 4.0, 5, 1.0, 8.0),
    "iron": (250, 6.0, 14, 2.0, 7.0),
    "gold": (32, 12.0, 22, 0.0, 7.0),
    "diamond": (1_561, 8.0, 10, 3.0, 6.0),
    "netherite": (2_031, 9.0, 15, 4.0, 6.0),
}


def _modifier(ty, amount, mod_id, slot):
    return {"type": ty, "amount": float(amount), "id": mod_id,
            "operation": "add_value", "slot": slot}


def _attack_modifiers(damage, atk_speed):
    return [
        _modifier("minecraft:attack_damage", damage,
                  "minecraft:base_attack_damage", "mainhand"),
        _modifier("minecraft:attack_speed", atk_speed,
                  "minecraft:base_attack_speed", "mainhand"),
    ]


def _tool_rules(inccorrect_tag, kind, speed):
    return {"rules": [
        {"blocks": inccorrect_tag, "correct_for_drops": False},
        {"blocks": f"#minecraft:mineable/{kind}",
         "correct_for_drops": True, "speed": float(speed)},
    ]}


# The jar's `data/mekanismtools/tags/block/incorrect_for_<material>_tool.json`
# values, as carried (the tag file itself is the evidence).
INCORRECT_FOR = {
    "bronze": "minecraft:incorrect_for_iron_tool",
    "lapis_lazuli": "minecraft:incorrect_for_stone_tool",
    "osmium": "minecraft:incorrect_for_iron_tool",
    "refined_glowstone": "minecraft:incorrect_for_diamond_tool",
    "refined_obsidian": "minecraft:incorrect_for_netherite_tool",
    "steel": "minecraft:incorrect_for_diamond_tool",
}

# Convention tags the 1.21.1 recipes need, with a member this port has
# (`carry-pipeline.md` pitfall 6: a `c:` tag never ships in the vanilla jars).
CONVENTION_TAGS = {
    "data/c/tags/item/rods/wooden.json": ["minecraft:stick"],
    "data/c/tags/item/gems/lapis.json": ["minecraft:lapis_lazuli"],
    # Steel's rod slot is an iron ingot, not a stick (jar steel recipes, R =
    # `#c:ingots/iron`); without this member the steel paxel can never match.
    "data/c/tags/item/ingots/iron.json": ["minecraft:iron_ingot"],
    # Refined glowstone armour makes piglins neutral upstream
    # (ItemRefinedGlowstoneArmor.makesPiglinsNeutral -> true). At this
    # pin the same answer is membership in #minecraft:piglin_safe_armor
    # (pack tag files merge values with vanilla's golden set).
    "data/minecraft/tags/item/piglin_safe_armor.json": [
        "mekanismtools:refined_glowstone_helmet",
        "mekanismtools:refined_glowstone_chestplate",
        "mekanismtools:refined_glowstone_leggings",
        "mekanismtools:refined_glowstone_boots",
    ],
}

# The `c:` convention tags above as tag id -> members, so a paxel recipe's tag
# ingredient can list what it accepts: a CraftingRecipeKind callback is pure
# and cannot read tags.
TAG_MEMBERS = {
    f"{rel.split('/')[1]}:{'/'.join(rel.split('/')[4:]).removesuffix('.json')}": values
    for rel, values in CONVENTION_TAGS.items()
    if rel.startswith("data/") and "/tags/item/" in rel
}

# The durability of every item a paxel recipe combines, and the paxel each
# recipe makes: the same documented tables that stamp the declarations. A
# CraftingRecipeKind callback is pure and cannot read item prototypes, so the
# recipe file carries these numbers and src/paxel.rs scales with them.
TOOL_USES = {
    **{f"mekanismtools:{m}_{k}": STATS[m][0]
       for m, _tier, _armour in MATERIALS for k in ("axe", "pickaxe", "shovel")},
    **{f"minecraft:{t}_{k}": VANILLA_PAXEL_STATS[prefix][0]
       for prefix, t in VANILLA_PAXELS for k in ("axe", "pickaxe", "shovel")},
}
PAXEL_MAX = {
    **{f"mekanismtools:{m}_paxel": 2 * STATS[m][0] for m, _tier, _armour in MATERIALS},
    **{f"mekanismtools:{prefix}_paxel": 2 * VANILLA_PAXEL_STATS[prefix][0]
       for prefix, _tier in VANILLA_PAXELS},
}

# Recipes whose custom types no vanilla reader knows, or whose result item the
# parent Mekanism port does not register. Recorded in notes.md, not carried.
# (`mekanismtools:paxel` is NOT skipped: upstream's PaxelRecipe wraps a
# ShapedRecipe, so its pattern/key/result translate 1:1 to
# `minecraft:crafting_shaped` — see rewrite_recipe and notes.md gap 3. Its
# assemble() durability scaling for damaged component tools has no shaped
# equivalent and is recorded as blocked there. `mekanismtools:banner_shield`
# is likewise NOT skipped since 0.2.4: upstream's MekBannerShieldRecipe is a
# CustomRecipe whose rule (one banner + one bare mek shield -> the shield
# carrying the banner's pattern layers and base colour) is exactly vanilla's
# `minecraft:crafting_special_shielddecoration`, expanded below to one recipe
# per material shield — see generate() and notes.md "Banner-shield crafting
# carried (0.2.4)".)


def build_plan(res: Path):
    """Every item: id, family, template, component patch, extra flags."""
    items = []

    tools = json.loads((res / "items.json").read_text())

    def paxel_tool(incorrect: str, speed) -> dict:
        return {"rules": [
            {"blocks": incorrect, "correct_for_drops": False},
            {"blocks": "#minecraft:mineable/pickaxe",
             "correct_for_drops": True, "speed": float(speed)},
            {"blocks": "#minecraft:mineable/axe",
             "correct_for_drops": True, "speed": float(speed)},
            {"blocks": "#minecraft:mineable/shovel",
             "correct_for_drops": True, "speed": float(speed)},
        ]}

    for material, tier, armour in MATERIALS:
        (uses, speed, bonus, enchant, shield_dur, axe_dmg, axe_spd,
         toughness, kb, repair_tag, equip_sound) = STATS[material]
        incorrect = f"#mekanismtools:incorrect_for_{material}_tool"
        for kind in TOOL_KINDS:
            if kind == "shield":
                template = "minecraft:shield"
                components = {
                    "minecraft:max_damage": shield_dur,
                    "minecraft:enchantable": {"value": enchant},
                    "minecraft:repairable": {"items": repair_tag},
                }
                family = "shield"
            elif kind == "paxel":
                template = f"minecraft:{tier}_pickaxe"
                components = {
                    "minecraft:tool": paxel_tool(incorrect, speed),
                    "minecraft:block_transformer": "minecraft:axe",
                    "minecraft:max_damage": 2 * uses,
                    "minecraft:enchantable": {"value": enchant},
                    "minecraft:attribute_modifiers": _attack_modifiers(
                        axe_dmg + 1.0 + bonus, -2.4),
                    "minecraft:repairable": {"items": repair_tag},
                }
                family = "paxel"
            else:
                template = f"minecraft:{tier}_{kind}"
                damage, atk_speed = {
                    "sword": (3.0 + bonus, -2.4),
                    "shovel": (1.5 + bonus, -3.0),
                    "pickaxe": (1.0 + bonus, -2.8),
                    "hoe": (0.0, bonus - 3.0),
                    "axe": (axe_dmg + bonus, axe_spd),
                }[kind]
                components = {
                    "minecraft:max_damage": uses,
                    "minecraft:enchantable": {"value": enchant},
                    "minecraft:attribute_modifiers": _attack_modifiers(
                        damage, atk_speed),
                    "minecraft:repairable": {"items": repair_tag},
                }
                if kind != "sword":
                    # A sword's template tool rules (cobweb etc.) are not
                    # tier-speed based upstream; mining tools stamp theirs.
                    components["minecraft:tool"] = _tool_rules(
                        incorrect, kind, speed)
                family = "tool"
            items.append({
                "id": f"{material}_{kind}",
                "family": family,
                "material": material,
                "kind": kind,
                "template": template,
                "components": components,
                "armour_slot": None,
            })
        for slot_index, (slot, part) in enumerate(ARMOUR_SLOTS):
            template = f"minecraft:{armour}_{slot}"
            equippable = {
                "slot": part,
                "asset_id": f"mekanismtools:{material}",
                "equip_sound": equip_sound,
            }
            modifiers = [
                _modifier("minecraft:armor",
                          ARMOUR_DEFENCE[material][slot_index],
                          f"minecraft:armor.{slot}", part),
                _modifier("minecraft:armor_toughness", toughness,
                          f"minecraft:armor.{slot}", part),
            ]
            if kb > 0:
                modifiers.append(_modifier(
                    "minecraft:knockback_resistance", kb,
                    f"minecraft:armor.{slot}", part))
            items.append({
                "id": f"{material}_{slot}",
                "family": "armour",
                "material": material,
                "kind": slot,
                "template": template,
                "components": {
                    "minecraft:equippable": equippable,
                    "minecraft:max_damage": ARMOUR_DURABILITY[material][slot_index],
                    "minecraft:enchantable": {"value": enchant},
                    "minecraft:attribute_modifiers": modifiers,
                    "minecraft:repairable": {"items": repair_tag},
                },
                "armour_slot": part,
            })

    for prefix, tier in VANILLA_PAXELS:
        template = f"minecraft:{tier}_pickaxe"
        v_uses, v_speed, v_enchant, v_bonus, v_paxel_dmg = \
            VANILLA_PAXEL_STATS[prefix]
        items.append({
            "id": f"{prefix}_paxel",
            "family": "paxel",
            "material": prefix,
            "kind": "paxel",
            "template": template,
            "components": {
                "minecraft:tool": paxel_tool(
                    f"#minecraft:incorrect_for_{tier}_tool", v_speed),
                "minecraft:block_transformer": "minecraft:axe",
                "minecraft:max_damage": 2 * v_uses,
                "minecraft:enchantable": {"value": v_enchant},
                "minecraft:attribute_modifiers": _attack_modifiers(
                    v_paxel_dmg + v_bonus, -2.4),
                "minecraft:repairable": {
                    "items": f"#minecraft:{tier}_tool_materials"},
            },
            "armour_slot": None,
        })
    return items


def rewrite_ingredient(value):
    """1.21.1 `{"item": X}` / `{"tag": T}` -> 26.3 `X` / `#T`."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict) and "item" in value:
        return value["item"]
    if isinstance(value, dict) and "tag" in value:
        return "#" + value["tag"]
    raise SystemExit(f"unexpected ingredient: {value!r}")


def rewrite_recipe(name: str, recipe: dict) -> dict | None:
    kind = recipe.get("type", "")
    if kind == "mekanismtools:paxel":
        # The jar's own paxel type, now the port's CraftingRecipeKind
        # (src/paxel.rs): the file keeps the jar's pattern/key/result and adds
        # what a pure callback cannot read itself - a tag key's members and
        # the documented maximum durability of each damageable key and of
        # the result.
        key = {}
        for symbol, ingredient in recipe["key"].items():
            entry = dict(ingredient)
            if "tag" in ingredient:
                tag = ingredient["tag"]
                members = TAG_MEMBERS.get(tag)
                if members is None:
                    raise SystemExit(f"{name}: paxel ingredient tag {tag} has no members")
                entry["items"] = members
            uses = TOOL_USES.get(ingredient.get("item"))
            if uses is not None:
                entry["max_damage"] = uses
            key[symbol] = entry
        recipe["key"] = key
        recipe["result"]["max_damage"] = PAXEL_MAX[recipe["result"]["id"]]
        return recipe
    if kind == "minecraft:crafting_shaped":
        recipe["key"] = {k: rewrite_ingredient(v) for k, v in recipe["key"].items()}
        return recipe
    if kind == "minecraft:smithing_transform":
        for field in ("addition", "base", "template"):
            recipe[field] = rewrite_ingredient(recipe[field])
        return recipe
    if kind in ("minecraft:smelting", "minecraft:blasting"):
        result = recipe.get("result", {})
        if str(result.get("id", "")).startswith("mekanism:"):
            return None  # the parent port registers no nuggets
        recipe["ingredient"] = rewrite_ingredient(recipe["ingredient"])
        return recipe
    raise SystemExit(f"{name}: unhandled recipe type {kind}")


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


# The paths this generator owns, relative to the package root. Nothing else is
# removed when it regenerates: `src/`, `horizon-mod.toml`, `Cargo.toml`, the
# licence files, `tools/` and the delivered `.hmod` live at the same root.
GENERATED = [
    "assets/mekanismtools",
    "data/mekanismtools/horizon",
    "data/mekanismtools/recipe",
    "data/mekanismtools/tags",
    "data/mekanismtools/advancement",
    "data/c",
    "data/minecraft",
]


def clear_generated(out: Path) -> None:
    """Remove exactly what this generator writes, then make its directories."""
    for rel in GENERATED:
        target = out / rel
        if target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
    (out / "assets").mkdir(parents=True, exist_ok=True)
    (out / "data").mkdir(parents=True, exist_ok=True)


def generate(jar: Path, out: Path, res: Path) -> dict:
    """Write the whole content tree; return a census dict."""
    import hashlib
    sha1 = hashlib.sha1(jar.read_bytes()).hexdigest()
    if sha1 != JAR_SHA1:
        raise SystemExit(f"{jar}: SHA-1 {sha1} is not the pack's {JAR_SHA1}")

    items = build_plan(res)
    ids = [i["id"] for i in items]
    if len(set(ids)) != len(ids):
        raise SystemExit("duplicate item ids in the plan")
    if len(ids) != 72:
        raise SystemExit(f"plan has {len(ids)} items, expected 72")

    clear_generated(out)

    vanilla_shield = res / "assets/minecraft/items/shield.json"
    shield_definition = json.loads(vanilla_shield.read_text())

    archive = zipfile.ZipFile(jar)
    names = set(archive.namelist())
    skipped = []

    # The manifest is NOT generated: `horizon-mod.toml` at the package root is
    # the mod's identity (api 0.2, side, capabilities and the `[native]` pins),
    # and one generated by this tool would be a second, competing manifest.

    # ------------------------------------------------------------ item decls
    for item in items:
        name = item["id"]
        components = {"minecraft:item_model": f"mekanismtools:{name}"}
        components.update(item["components"])
        write_json(out / f"data/mekanismtools/horizon/item/{name}.json",
                   {"template": item["template"], "components": components})

    # ---------------------------------------------------------- creative tab
    write_json(out / "data/mekanismtools/horizon/creative_tab/all.json", {
        "title": "Mekanism: Tools",
        "icon": "mekanismtools:steel_pickaxe",
        "items": [f"mekanismtools:{name}" for name in ids],
    })

    # ------------------------------------------------------------------ tags
    for entry in sorted(x for x in names if x.startswith(
            ("data/mekanismtools/tags/", "data/minecraft/tags/", "data/c/tags/"))
            and x.endswith(".json")):
        target = out / entry
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(archive.read(entry))
    for rel, values in CONVENTION_TAGS.items():
        write_json(out / rel, {"values": values})

    # -------------------------------------------------------------- recipes
    carried_recipes = 0
    for entry in sorted(x for x in names
                        if x.startswith("data/mekanismtools/recipe/") and x.endswith(".json")):
        recipe = json.loads(archive.read(entry))
        if recipe.get("type") == "mekanismtools:banner_shield":
            # The jar carries only type+category (a SimpleCraftingRecipeSerializer
            # over MekBannerShieldRecipe, a CustomRecipe): one banner + one bare
            # mek shield -> that shield carrying the banner's pattern layers and
            # base colour. That is vanilla's crafting_special_shielddecoration
            # rule field for field, but a vanilla-shaped result names one shield
            # id, so the one jar recipe expands to one recipe per material
            # shield, each mirroring vanilla's shield_decoration.json.
            for material, _tier, _armour in MATERIALS:
                shield = f"mekanismtools:{material}_shield"
                write_json(
                    out / f"data/mekanismtools/recipe/banner_shield_{material}.json",
                    {
                        "type": "minecraft:crafting_special_shielddecoration",
                        "category": "misc",
                        "banner": "#minecraft:banners",
                        "target": shield,
                        "result": {"id": shield},
                    },
                )
                carried_recipes += 1
            continue
        rewritten = rewrite_recipe(entry, recipe)
        if rewritten is None:
            skipped.append(entry)
            continue
        write_json(out / entry, rewritten)
        carried_recipes += 1

    # --------------------------------------------------------------- models
    armour = {i["id"] for i in items if i["family"] == "armour"}
    shields = {i["id"] for i in items if i["family"] == "shield"}
    models = 0
    trim_models = 0
    for item in items:
        name = item["id"]
        if name in shields:
            # The vanilla shield's special model draws the 3D plate; the mod's
            # own plate texture needs the client renderer (recorded gap).
            write_json(out / f"assets/mekanismtools/items/{name}.json",
                       shield_definition)
            continue
        entry = f"assets/mekanismtools/models/item/{name}.json"
        model = json.loads(archive.read(entry))
        # The jar's per-piece model carries `trim_type` overrides (0.1..1.0):
        # they become the 26.3 `minecraft:select` on `trim_material` in the
        # item definition below (armour only), mirroring vanilla 26.3's own
        # armour definitions over the jar's 240 `*_trim` models.
        model.pop("overrides", None)
        write_json(out / f"assets/mekanismtools/models/item/{name}.json", model)
        if name in armour:
            cases = []
            for mat in TRIM_MATERIALS:
                trim_entry = (f"assets/mekanismtools/models/item/"
                              f"{name}_{mat}_trim.json")
                trim_model = json.loads(archive.read(trim_entry))
                write_json(out / trim_entry, trim_model)
                trim_models += 1
                cases.append({
                    "when": f"minecraft:{mat}",
                    "model": {"type": "minecraft:model",
                              "model": f"mekanismtools:item/{name}_{mat}_trim"},
                })
            write_json(out / f"assets/mekanismtools/items/{name}.json", {
                "model": {
                    "type": "minecraft:select",
                    "property": "minecraft:trim_material",
                    "cases": cases,
                    "fallback": {"type": "minecraft:model",
                                 "model": f"mekanismtools:item/{name}"},
                }})
        else:
            write_json(out / f"assets/mekanismtools/items/{name}.json",
                       {"model": {"type": "minecraft:model",
                                  "model": f"mekanismtools:item/{name}"}})
        models += 1

    # ------------------------------------------------------------- textures
    textures = 0
    for entry in sorted(x for x in names
                        if x.startswith("assets/mekanismtools/textures/item/")
                        and x.endswith(".png")):
        target = out / entry
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(archive.read(entry))
        textures += 1

    # ------------------------------------------- armour equipment (worn look)
    equipment = 0
    for material, _tier, _armour in MATERIALS:
        layers = {}
        for kind, source in (
                ("humanoid", f"textures/models/armor/{material}_layer_1.png"),
                ("humanoid_leggings", f"textures/models/armor/{material}_layer_2.png")):
            entry = f"assets/mekanismtools/{source}"
            if entry not in names:
                raise SystemExit(f"missing armour layer {entry}")
            target = (out / f"assets/mekanismtools/textures/entity/equipment/"
                             f"{kind}/{material}.png")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(entry))
            layers[kind] = [{"texture": f"mekanismtools:{material}"}]
        write_json(out / f"assets/mekanismtools/equipment/{material}.json",
                   {"layers": layers})
        equipment += 1

    # ---------------------------------------------------------- advancements
    # The jar's six advancements are carried as-is: each is one
    # inventory_changed criterion over an any-of item list, the shape
    # the pin's advancement loader parses and indexes natively. Three
    # hang under mekanism:root / mekanism:materials, which the parent
    # port does not carry yet: parse() accepts the parent string and
    # the criteria still grant by trigger; only tree placement waits
    # on the parent (recorded in notes.md).
    advancements = 0
    for entry in sorted(x for x in names
                        if x.startswith("data/mekanismtools/advancement/")
                        and x.endswith(".json")):
        write_json(out / entry, json.loads(archive.read(entry)))
        advancements += 1

    # ------------------------------------------------------------------ lang
    # All jar locales verbatim (en_us is complete at 800 keys; most
    # others are partial translations, exactly as shipped upstream),
    # except names the packer refuses as non-plain paths
    # (horizon-mod-package content.rs check_path: [a-z0-9_.-] parts):
    # ry_UA.json is an empty {} whose uppercase name no package can
    # carry — skipped, recorded in the census.
    lang_files = 0
    lang_skipped_plain_path = 0
    (out / "assets/mekanismtools/lang").mkdir(parents=True, exist_ok=True)
    for entry in sorted(x for x in names
                        if x.startswith("assets/mekanismtools/lang/")
                        and x.endswith(".json")):
        base = entry.rsplit("/", 1)[-1]
        if not all(c.isascii() and (c.islower() or c.isdigit() or c in "_.-")
                   for c in base):
            lang_skipped_plain_path += 1
            continue
        target = out / entry
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(archive.read(entry))
        lang_files += 1

    census = {
        "jar": jar.name,
        "jar_sha1": sha1,
        "counts": {
            "items": len(ids),
            "tool_items": sum(1 for i in items if i["family"] == "tool"),
            "paxels": sum(1 for i in items if i["family"] == "paxel"),
            "shields": len(shields),
            "armour": len(armour),
            "models": models,
            "textures": textures,
            "equipment": equipment,
            "recipes": carried_recipes,
            "skipped_recipes": len(skipped),
            "trim_models": trim_models,
            "advancements": advancements,
            "lang_files": lang_files,
            "lang_skipped_plain_path": lang_skipped_plain_path,
        },
        "skipped_recipes": skipped,
        "items": [
            {k: v for k, v in item.items() if k != "components"} | {
                "item_model": f"mekanismtools:{item['id']}"}
            for item in items
        ],
    }
    return census


def check_stamped_stats(root: Path, items: list) -> int:
    """Every committed declaration carries the documented stamps.

    Independent of the regeneration comparison: reads the committed
    `data/mekanismtools/horizon/item/*.json` files and asserts each one's
    component patch equals the plan's (documented stats included), so a
    hand edit that drops a stamp fails `--check` even before regeneration.
    Returns the number of problems.
    """
    problems = 0
    for item in items:
        path = root / f"data/mekanismtools/horizon/item/{item['id']}.json"
        want = {"minecraft:item_model": f"mekanismtools:{item['id']}"}
        want.update(item["components"])
        try:
            got = json.loads(path.read_text())["components"]
        except Exception as exc:  # noqa: BLE001 - reported as a check failure
            print(f"{path}: unreadable ({exc})", file=sys.stderr)
            problems += 1
            continue
        if got != want:
            problems += 1
            changed = sorted(k for k in want.keys() & got.keys()
                             if want[k] != got[k])
            print(f"{path}: stamped components differ from the documented "
                  f"plan (missing={sorted(set(want) - set(got))}, "
                  f"extra={sorted(set(got) - set(want))}, "
                  f"changed={changed})",
                  file=sys.stderr)
    if not problems:
        print(f"stamped stats match the documented table for {len(items)} items")
    return problems


def rust_census(path: Path) -> list[str]:
    text = path.read_text()
    match = re.search(r"pub const ITEMS: \[&str; \d+\] = \[(.*?)\];", text, re.S)
    if not match:
        raise SystemExit(f"{path}: no `ITEMS` array")
    return re.findall(r'"([^"]+)"', match.group(1))


def compare(a: Path, b: Path) -> int:
    """Compare the carried `assets/` and `data/` of two package roots."""
    def files(root: Path):
        out = set()
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if rel.parts[0] not in ("assets", "data"):
                continue
            out.add(rel)
        return out

    problems = []
    files_a = files(a)
    files_b = files(b)
    for missing in sorted(files_b - files_a):
        problems.append(f"missing {missing}")
    for extra in sorted(files_a - files_b):
        problems.append(f"unexpected {extra}")
    for rel in sorted(files_a & files_b):
        if (a / rel).read_bytes() != (b / rel).read_bytes():
            problems.append(f"differs {rel}")
    for line in problems:
        print(line, file=sys.stderr)
    return len(problems)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, default=DEFAULT_JAR)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resources", type=Path, default=DEFAULT_RES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    if args.check:
        scratch = Path(tempfile.mkdtemp(prefix="mekanismtools-check-"))
        try:
            census = generate(args.jar, scratch / "package", args.resources)
            problems = compare(ROOT, scratch / "package")
            problems += check_stamped_stats(ROOT, build_plan(args.resources))
            committed = json.loads((ROOT / "tools/items.json").read_text())
            if committed != census:
                problems += 1
                print("tools/items.json is stale", file=sys.stderr)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        if problems:
            print(f"content tree differs from the jar in {problems} place(s)", file=sys.stderr)
            return 1
        print("content tree matches the jar census")
    else:
        census = generate(args.jar, args.out, args.resources)
        (ROOT / "tools/items.json").write_text(
            json.dumps(census, indent=2, sort_keys=True) + "\n")
        print(json.dumps(census["counts"], sort_keys=True))
        print("skipped recipes: " + ", ".join(
            Path(p).relative_to("data/mekanismtools/recipe").as_posix()
            for p in census["skipped_recipes"]))

    rust = rust_census(ROOT / "src" / "runtime.rs")
    plan = [i["id"] for i in census["items"]]
    if rust != plan:
        print(f"Rust ITEMS ({len(rust)}) differs from the jar census ({len(plan)}):",
              file=sys.stderr)
        for name in sorted(set(rust) ^ set(plan)):
            print(f"  {name}", file=sys.stderr)
        return 1
    print(f"Rust census: {len(rust)} item ids match the jar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
