// Mekanism: Tools for Horizon — the pure rules and the carried item census.
//
// Ported from Mekanism: Tools 10.7.19.85 (mekanism/Mekanism, MIT) for
// Minecraft Java 26.4.1 on Horizon `ee172b7`. This is a clean-room rewrite: the
// jar's own data files were read (item models, recipes, tags, lang) and its
// Java was not.
//
// The 72 items are declared at the package root from 26.3 vanilla item
// templates. This module spells out the families, the template map, the armour
// equipment ids, the paxel rule shape the content generator writes, and the
// paxel durability rule the crafting kind (`src/paxel.rs`) applies, so all of
// it is testable without the game.
//
// Evidence for each choice:
//   * a tool's tier is the jar's own block tag
//     `data/mekanismtools/tags/block/incorrect_for_<material>_tool.json`
//     (lapis → stone, bronze/osmium → iron, glowstone/steel → diamond,
//     obsidian → netherite);
//   * a paxel is pickaxe + axe + shovel upstream, so its `minecraft:tool`
//     component unions the three `mineable` tags at the template's own speed;
//   * an armour piece takes the material class with the nearest documented
//     defence total (see `notes.md`, "Template map and deviations").

/// The durability a paxel keeps when it is assembled from damageable
/// component stacks: upstream `PaxelRecipe.assemble()` scales the result's
/// maximum durability by the components' remaining fraction,
///
/// `kept = result_max * sum(max - damage) / sum(max)`,
///
/// truncated toward zero exactly as upstream's `MathUtils.clampToInt` does.
/// Every component fresh (or none damageable) keeps the full result, as
/// upstream returns the crafted stack untouched in that case; `None` when the
/// fraction truncates to zero (upstream returns an empty result then).
pub fn paxel_durability(result_max: u32, components: &[(u32, u32)]) -> Option<u32> {
    let mut kept: u64 = 0;
    let mut total: u64 = 0;
    for &(max, damage) in components {
        if max == 0 {
            continue;
        }
        total += u64::from(max);
        kept += u64::from(max.saturating_sub(damage));
    }
    if result_max == 0 {
        return None;
    }
    if kept == total {
        return Some(result_max);
    }
    let scaled = u64::from(result_max) * kept / total;
    let scaled = u32::try_from(scaled).expect("bounded by result_max");
    (scaled > 0).then_some(scaled)
}

/// `(material, tool tier, armour template material)`, from the jar's
/// `incorrect_for_<material>_tool` tags and the wiki's defence totals.
pub const MATERIALS: [(&str, &str, &str); 6] = [
    ("bronze", "iron", "diamond"),
    ("lapis_lazuli", "stone", "golden"),
    ("osmium", "iron", "diamond"),
    ("refined_glowstone", "diamond", "diamond"),
    ("refined_obsidian", "netherite", "netherite"),
    ("steel", "diamond", "diamond"),
];

/// The vanilla paxels: `(item prefix, vanilla material)`.
pub const VANILLA_PAXELS: [(&str, &str); 6] = [
    ("wood", "wooden"),
    ("stone", "stone"),
    ("iron", "iron"),
    ("gold", "golden"),
    ("diamond", "diamond"),
    ("netherite", "netherite"),
];

#[cfg(test)]
mod tests {
    use super::*;

    /// The jar's tool kinds (`ToolsItems`, one family per material).
    pub const TOOL_KINDS: [&str; 7] = [
        "axe", "hoe", "paxel", "pickaxe", "shield", "shovel", "sword",
    ];

    /// Armour slots and the equipment slot each one goes in.
    pub const ARMOUR_SLOTS: [(&str, &str); 4] = [
        ("helmet", "head"),
        ("chestplate", "chest"),
        ("leggings", "legs"),
        ("boots", "feet"),
    ];

    /// The jar's `incorrect_for_<material>_tool` block tags (carried by the
    /// content mod), i.e. the harvest tier of each material's tools.
    pub const INCORRECT_FOR: [(&str, &str); 6] = [
        ("bronze", "#minecraft:incorrect_for_iron_tool"),
        ("lapis_lazuli", "#minecraft:incorrect_for_stone_tool"),
        ("osmium", "#minecraft:incorrect_for_iron_tool"),
        ("refined_glowstone", "#minecraft:incorrect_for_diamond_tool"),
        (
            "refined_obsidian",
            "#minecraft:incorrect_for_netherite_tool",
        ),
        ("steel", "#minecraft:incorrect_for_diamond_tool"),
    ];

    /// Every id the jar registers, in the generator's order (family by family).
    pub const ITEMS: [&str; 72] = [
        "bronze_axe",
        "bronze_hoe",
        "bronze_paxel",
        "bronze_pickaxe",
        "bronze_shield",
        "bronze_shovel",
        "bronze_sword",
        "bronze_helmet",
        "bronze_chestplate",
        "bronze_leggings",
        "bronze_boots",
        "lapis_lazuli_axe",
        "lapis_lazuli_hoe",
        "lapis_lazuli_paxel",
        "lapis_lazuli_pickaxe",
        "lapis_lazuli_shield",
        "lapis_lazuli_shovel",
        "lapis_lazuli_sword",
        "lapis_lazuli_helmet",
        "lapis_lazuli_chestplate",
        "lapis_lazuli_leggings",
        "lapis_lazuli_boots",
        "osmium_axe",
        "osmium_hoe",
        "osmium_paxel",
        "osmium_pickaxe",
        "osmium_shield",
        "osmium_shovel",
        "osmium_sword",
        "osmium_helmet",
        "osmium_chestplate",
        "osmium_leggings",
        "osmium_boots",
        "refined_glowstone_axe",
        "refined_glowstone_hoe",
        "refined_glowstone_paxel",
        "refined_glowstone_pickaxe",
        "refined_glowstone_shield",
        "refined_glowstone_shovel",
        "refined_glowstone_sword",
        "refined_glowstone_helmet",
        "refined_glowstone_chestplate",
        "refined_glowstone_leggings",
        "refined_glowstone_boots",
        "refined_obsidian_axe",
        "refined_obsidian_hoe",
        "refined_obsidian_paxel",
        "refined_obsidian_pickaxe",
        "refined_obsidian_shield",
        "refined_obsidian_shovel",
        "refined_obsidian_sword",
        "refined_obsidian_helmet",
        "refined_obsidian_chestplate",
        "refined_obsidian_leggings",
        "refined_obsidian_boots",
        "steel_axe",
        "steel_hoe",
        "steel_paxel",
        "steel_pickaxe",
        "steel_shield",
        "steel_shovel",
        "steel_sword",
        "steel_helmet",
        "steel_chestplate",
        "steel_leggings",
        "steel_boots",
        "wood_paxel",
        "stone_paxel",
        "iron_paxel",
        "gold_paxel",
        "diamond_paxel",
        "netherite_paxel",
    ];

    /// The template item a carried item copies: one vanilla item of the same
    /// kind at the material's own tier.
    pub fn template_for(material: &str, kind: &str) -> Option<String> {
        let (_, tier, armour) = MATERIALS.iter().find(|(m, _, _)| *m == material)?;
        Some(match kind {
            "shield" => "minecraft:shield".to_owned(),
            "paxel" => format!("minecraft:{tier}_pickaxe"),
            "helmet" | "chestplate" | "leggings" | "boots" => {
                format!("minecraft:{armour}_{kind}")
            }
            _ => format!("minecraft:{tier}_{kind}"),
        })
    }

    /// The equipment asset a modded armour piece names, so the worn layer is
    /// the mod's own (`assets/mekanismtools/equipment/<material>.json`).
    pub fn equipment_id(material: &str) -> String {
        format!("mekanismtools:{material}")
    }

    /// A paxel's `minecraft:tool.rules`: the material gate first (no drops),
    /// then the pickaxe, axe and shovel `mineable` tags at the template's own
    /// speed, since a paxel is all three tools upstream.
    pub fn paxel_rules(incorrect_for: &str, speed: f32) -> Vec<(String, bool, Option<f32>)> {
        let mut rules = vec![(incorrect_for.to_owned(), false, None)];
        for tag in ["pickaxe", "axe", "shovel"] {
            rules.push((format!("#minecraft:mineable/{tag}"), true, Some(speed)));
        }
        rules
    }

    /// The census built from the tables, in the generator's order.
    fn ids() -> Vec<String> {
        let mut out = Vec::new();
        for (material, _, _) in MATERIALS {
            for kind in TOOL_KINDS {
                out.push(format!("{material}_{kind}"));
            }
            for (slot, _) in ARMOUR_SLOTS {
                out.push(format!("{material}_{slot}"));
            }
        }
        for (prefix, _) in VANILLA_PAXELS {
            out.push(format!("{prefix}_paxel"));
        }
        out
    }

    #[test]
    fn the_census_is_72_unique_items_in_generator_order() {
        let built = ids();
        assert_eq!(built.len(), 72);
        assert_eq!(built, ITEMS, "ITEMS must be the table-derived census");
        let unique: std::collections::BTreeSet<_> = ITEMS.iter().collect();
        assert_eq!(unique.len(), ITEMS.len(), "duplicate item id");
    }

    #[test]
    fn every_material_has_all_seven_tools_and_all_four_armour_slots() {
        for (material, _, _) in MATERIALS {
            for kind in TOOL_KINDS {
                let id = format!("{material}_{kind}");
                assert!(ITEMS.contains(&id.as_str()), "{id} is missing");
            }
            for (slot, _) in ARMOUR_SLOTS {
                let id = format!("{material}_{slot}");
                assert!(ITEMS.contains(&id.as_str()), "{id} is missing");
            }
        }
    }

    #[test]
    fn the_vanilla_paxels_are_the_six_vanilla_tiers() {
        let paxels: Vec<_> = ITEMS
            .iter()
            .filter(|id| id.ends_with("_paxel"))
            .filter(|id| VANILLA_PAXELS.iter().any(|(p, _)| id.starts_with(p)))
            .copied()
            .collect();
        assert_eq!(paxels.len(), 6, "exactly six vanilla paxels");
        for (prefix, _) in VANILLA_PAXELS {
            assert!(paxels.contains(&format!("{prefix}_paxel").as_str()));
        }
    }

    #[test]
    fn a_tool_takes_the_template_of_its_own_tier() {
        assert_eq!(
            template_for("lapis_lazuli", "pickaxe").unwrap(),
            "minecraft:stone_pickaxe"
        );
        assert_eq!(
            template_for("bronze", "sword").unwrap(),
            "minecraft:iron_sword"
        );
        assert_eq!(template_for("osmium", "axe").unwrap(), "minecraft:iron_axe");
        assert_eq!(
            template_for("steel", "sword").unwrap(),
            "minecraft:diamond_sword"
        );
        assert_eq!(
            template_for("refined_glowstone", "pickaxe").unwrap(),
            "minecraft:diamond_pickaxe"
        );
        assert_eq!(
            template_for("refined_obsidian", "shovel").unwrap(),
            "minecraft:netherite_shovel"
        );
        assert_eq!(template_for("steel", "shield").unwrap(), "minecraft:shield");
        assert_eq!(
            template_for("steel", "paxel").unwrap(),
            "minecraft:diamond_pickaxe"
        );
        assert_eq!(template_for("iron", "nope"), None);
    }

    #[test]
    fn armour_takes_the_documented_class_and_its_own_equipment_asset() {
        assert_eq!(
            template_for("lapis_lazuli", "helmet").unwrap(),
            "minecraft:golden_helmet"
        );
        assert_eq!(
            template_for("steel", "chestplate").unwrap(),
            "minecraft:diamond_chestplate"
        );
        assert_eq!(
            template_for("refined_obsidian", "leggings").unwrap(),
            "minecraft:netherite_leggings"
        );
        assert_eq!(equipment_id("osmium"), "mekanismtools:osmium");
        for (material, _, _) in MATERIALS {
            assert_eq!(equipment_id(material), format!("mekanismtools:{material}"));
        }
    }

    #[test]
    fn the_armour_slots_are_the_four_equipment_parts() {
        let parts: Vec<_> = ARMOUR_SLOTS.iter().map(|(_, part)| *part).collect();
        assert_eq!(parts, ["head", "chest", "legs", "feet"]);
    }

    #[test]
    fn a_paxel_unions_pickaxe_axe_and_shovel_at_one_speed() {
        let rules = paxel_rules("#mekanismtools:incorrect_for_steel_tool", 8.0);
        assert_eq!(rules.len(), 4);
        assert_eq!(
            rules[0],
            (
                "#mekanismtools:incorrect_for_steel_tool".to_owned(),
                false,
                None
            )
        );
        let tags: Vec<_> = rules[1..].iter().map(|(tag, _, _)| tag.as_str()).collect();
        assert_eq!(
            tags,
            [
                "#minecraft:mineable/pickaxe",
                "#minecraft:mineable/axe",
                "#minecraft:mineable/shovel"
            ]
        );
        for (_, correct, speed) in &rules[1..] {
            assert!(correct, "the three mining rules are correct for drops");
            assert_eq!(*speed, Some(8.0), "they keep the template's speed");
        }
    }

    /// Documented per-material figures for the shipped jar
    /// (`MekanismTools-1.21.1-10.7.19.85`, upstream tag
    /// `v1.21.1-10.7.19.85`). Per-kind damage defaults come from
    /// `BaseMekanismMaterial` (sword +3/-2.4, shovel +1.5/-3.0, pickaxe
    /// +1/-2.8, hoe `-bonus`/`bonus-3`, paxel `axe+1`/-2.4 with `2*uses`
    /// durability); a tool's total attack damage is its kind modifier plus
    /// the material bonus.
    pub struct MaterialStats {
        pub material: &'static str,
        pub uses: i32,
        pub speed: f32,
        pub bonus: f32,
        pub enchant: i32,
        pub shield: i32,
        pub axe_dmg: f32,
        pub axe_spd: f32,
        pub toughness: f32,
        pub kb: f32,
    }

    pub const STATS: [MaterialStats; 6] = [
        MaterialStats {
            material: "bronze",
            uses: 375,
            speed: 7.0,
            bonus: 2.0,
            enchant: 10,
            shield: 403,
            axe_dmg: 7.0,
            axe_spd: -3.0,
            toughness: 1.0,
            kb: 0.0,
        },
        MaterialStats {
            material: "lapis_lazuli",
            uses: 128,
            speed: 9.0,
            bonus: 1.0,
            enchant: 32,
            shield: 224,
            axe_dmg: 4.0,
            axe_spd: -2.9,
            toughness: 0.0,
            kb: 0.0,
        },
        MaterialStats {
            material: "osmium",
            uses: 1_024,
            speed: 4.0,
            bonus: 4.0,
            enchant: 14,
            shield: 672,
            axe_dmg: 8.0,
            axe_spd: -3.3,
            toughness: 3.0,
            kb: 0.1,
        },
        MaterialStats {
            material: "refined_glowstone",
            uses: 384,
            speed: 15.0,
            bonus: 2.0,
            enchant: 20,
            shield: 381,
            axe_dmg: 6.0,
            axe_spd: -2.9,
            toughness: 0.0,
            kb: 0.0,
        },
        MaterialStats {
            material: "refined_obsidian",
            uses: 4_096,
            speed: 12.0,
            bonus: 8.0,
            enchant: 18,
            shield: 1_680,
            axe_dmg: 7.0,
            axe_spd: -2.9,
            toughness: 5.0,
            kb: 0.2,
        },
        MaterialStats {
            material: "steel",
            uses: 500,
            speed: 8.0,
            bonus: 3.0,
            enchant: 16,
            shield: 448,
            axe_dmg: 7.0,
            axe_spd: -3.0,
            toughness: 2.0,
            kb: 0.0,
        },
    ];

    /// Armour durability per slot (helmet, chestplate, leggings, boots),
    /// aligned with `STATS`.
    pub const ARMOUR_DURABILITY: [[i32; 4]; 6] = [
        [198, 288, 270, 234],
        [110, 160, 150, 130],
        [330, 480, 450, 390],
        [187, 272, 255, 221],
        [825, 1_200, 1_125, 975],
        [220, 320, 300, 260],
    ];

    /// Armour defence per slot (helmet, chestplate, leggings, boots).
    pub const ARMOUR_DEFENCE: [[i32; 4]; 6] = [
        [3, 7, 6, 2],
        [1, 4, 3, 1],
        [4, 8, 6, 3],
        [3, 8, 6, 3],
        [6, 12, 8, 5],
        [3, 8, 6, 3],
    ];

    /// Vanilla paxel tiers: `(prefix, uses, speed, enchantability, attack
    /// bonus, paxel damage modifier)`; a vanilla paxel's durability is
    /// `2*uses` at attack speed -2.4 (`VanillaPaxelMaterial`).
    pub const VANILLA_PAXEL_STATS: [(&str, i32, f32, i32, f32, f32); 6] = [
        ("wood", 59, 2.0, 15, 0.0, 7.0),
        ("stone", 131, 4.0, 5, 1.0, 8.0),
        ("iron", 250, 6.0, 14, 2.0, 7.0),
        ("gold", 32, 12.0, 22, 0.0, 7.0),
        ("diamond", 1_561, 8.0, 10, 3.0, 6.0),
        ("netherite", 2_031, 9.0, 15, 4.0, 6.0),
    ];

    fn declaration(id: &str) -> String {
        let path = format!(
            "{}/data/mekanismtools/horizon/item/{id}.json",
            env!("CARGO_MANIFEST_DIR")
        );
        std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("{path}: {e}"))
    }

    fn int_after(text: &str, key: &str) -> Option<i32> {
        let start = text.find(key)? + key.len();
        let digits: String = text[start..]
            .chars()
            .skip_while(|c| !c.is_ascii_digit() && *c != '-')
            .take_while(|c| c.is_ascii_digit() || *c == '-')
            .collect();
        digits.parse().ok()
    }

    fn float_after(text: &str, key: &str) -> Option<f64> {
        let start = text.find(key)? + key.len();
        let rest = &text[start..];
        let rest = rest.trim_start_matches(|c: char| !(c.is_ascii_digit() || c == '-'));
        let end = rest
            .find(|c: char| !(c.is_ascii_digit() || matches!(c, '.' | '-')))
            .unwrap_or(rest.len());
        rest[..end].trim().parse().ok()
    }

    /// `(attribute type, amount)` pairs from the declaration's stamped
    /// `minecraft:attribute_modifiers` list (absent => empty).
    fn attribute_amounts(text: &str) -> Vec<(String, f64)> {
        let Some(start) = text.find("\"minecraft:attribute_modifiers\"") else {
            return Vec::new();
        };
        let rest = &text[start..];
        let end = rest.find("],").unwrap_or(rest.len());
        let segment = &rest[..end];
        let mut out = Vec::new();
        for chunk in segment.split('{').skip(1) {
            let Some(amount) = float_after(chunk, "\"amount\":") else {
                continue;
            };
            let ty = chunk
                .split("\"type\": \"")
                .nth(1)
                .and_then(|s| s.split('"').next())
                .unwrap_or("")
                .to_owned();
            out.push((ty, amount));
        }
        out
    }

    fn attribute(text: &str, ty: &str) -> Option<f64> {
        attribute_amounts(text)
            .iter()
            .find(|(t, _)| t == ty)
            .map(|(_, amount)| *amount)
    }

    #[test]
    fn declarations_stamp_the_documented_per_material_stats() {
        for (index, stats) in STATS.iter().enumerate() {
            let material = stats.material;
            let uses = &stats.uses;
            let speed = &stats.speed;
            let bonus = &stats.bonus;
            let enchant = &stats.enchant;
            let shield = &stats.shield;
            let axe_dmg = &stats.axe_dmg;
            let axe_spd = &stats.axe_spd;
            let toughness = &stats.toughness;
            let kb = &stats.kb;
            let approx = |got: f64, want: f32, what: &str, id: &str| {
                assert!(
                    (got - f64::from(want)).abs() < 1e-4,
                    "{id}: {what} is {got}, documented {want}"
                );
            };
            let check_tool = |id: &str, damage: f32, atk_speed: f32, mining_speed: Option<f32>| {
                let text = declaration(id);
                assert_eq!(
                    int_after(&text, "\"minecraft:max_damage\":"),
                    Some(*uses),
                    "{id}: max_damage"
                );
                assert_eq!(
                    int_after(&text, "\"value\":"),
                    Some(*enchant),
                    "{id}: enchantable"
                );
                let dmg = attribute(&text, "minecraft:attack_damage")
                    .unwrap_or_else(|| panic!("{id}: no attack_damage modifier stamped"));
                approx(dmg, damage, "attack_damage amount", id);
                let spd = attribute(&text, "minecraft:attack_speed")
                    .unwrap_or_else(|| panic!("{id}: no attack_speed modifier stamped"));
                approx(spd, atk_speed, "attack_speed amount", id);
                if let Some(want) = mining_speed {
                    let got = float_after(&text, "\"speed\":")
                        .unwrap_or_else(|| panic!("{id}: no tool speed stamped"));
                    approx(got, want, "tool speed", id);
                }
            };
            for kind in ["axe", "hoe", "pickaxe", "shovel", "sword"] {
                let id = format!("{material}_{kind}");
                let (damage, atk_speed, mining) = match kind {
                    "sword" => (3.0 + bonus, -2.4, None),
                    "shovel" => (1.5 + bonus, -3.0, Some(*speed)),
                    "pickaxe" => (1.0 + bonus, -2.8, Some(*speed)),
                    "hoe" => (0.0, bonus - 3.0, Some(*speed)),
                    _ => (axe_dmg + bonus, *axe_spd, Some(*speed)),
                };
                check_tool(&id, damage, atk_speed, mining);
            }
            let paxel = format!("{material}_paxel");
            {
                let text = declaration(&paxel);
                assert_eq!(
                    int_after(&text, "\"minecraft:max_damage\":"),
                    Some(2 * uses),
                    "{paxel}: max_damage"
                );
                assert_eq!(
                    int_after(&text, "\"value\":"),
                    Some(*enchant),
                    "{paxel}: enchantable"
                );
                approx(
                    attribute(&text, "minecraft:attack_damage")
                        .unwrap_or_else(|| panic!("{paxel}: no attack_damage modifier stamped")),
                    axe_dmg + 1.0 + bonus,
                    "attack_damage amount",
                    &paxel,
                );
                approx(
                    attribute(&text, "minecraft:attack_speed")
                        .unwrap_or_else(|| panic!("{paxel}: no attack_speed modifier stamped")),
                    -2.4,
                    "attack_speed amount",
                    &paxel,
                );
                approx(
                    float_after(&text, "\"speed\":")
                        .unwrap_or_else(|| panic!("{paxel}: no tool speed stamped")),
                    *speed,
                    "tool speed",
                    &paxel,
                );
            }
            let shield_id = format!("{material}_shield");
            {
                let text = declaration(&shield_id);
                assert_eq!(
                    int_after(&text, "\"minecraft:max_damage\":"),
                    Some(*shield),
                    "{shield_id}: max_damage"
                );
                assert_eq!(
                    int_after(&text, "\"value\":"),
                    Some(*enchant),
                    "{shield_id}: enchantable"
                );
            }
            for (slot_index, (slot, _)) in ARMOUR_SLOTS.iter().enumerate() {
                let id = format!("{material}_{slot}");
                let text = declaration(&id);
                assert_eq!(
                    int_after(&text, "\"minecraft:max_damage\":"),
                    Some(ARMOUR_DURABILITY[index][slot_index]),
                    "{id}: max_damage"
                );
                assert_eq!(
                    int_after(&text, "\"value\":"),
                    Some(*enchant),
                    "{id}: enchantable"
                );
                approx(
                    attribute(&text, "minecraft:armor")
                        .unwrap_or_else(|| panic!("{id}: no armor modifier stamped")),
                    ARMOUR_DEFENCE[index][slot_index] as f32,
                    "armor amount",
                    &id,
                );
                approx(
                    attribute(&text, "minecraft:armor_toughness")
                        .unwrap_or_else(|| panic!("{id}: no armor_toughness modifier stamped")),
                    *toughness,
                    "armor_toughness amount",
                    &id,
                );
                if *kb > 0.0 {
                    approx(
                        attribute(&text, "minecraft:knockback_resistance")
                            .unwrap_or_else(|| panic!("{id}: no knockback_resistance stamped")),
                        *kb,
                        "knockback_resistance amount",
                        &id,
                    );
                }
            }
        }
        for (prefix, uses, speed, enchant, bonus, paxel_dmg) in VANILLA_PAXEL_STATS {
            let id = format!("{prefix}_paxel");
            let text = declaration(&id);
            assert_eq!(
                int_after(&text, "\"minecraft:max_damage\":"),
                Some(2 * uses),
                "{id}: max_damage"
            );
            assert_eq!(
                int_after(&text, "\"value\":"),
                Some(enchant),
                "{id}: enchantable"
            );
            let dmg = attribute(&text, "minecraft:attack_damage")
                .unwrap_or_else(|| panic!("{id}: no attack_damage modifier stamped"));
            assert!(
                (dmg - f64::from(paxel_dmg + bonus)).abs() < 1e-4,
                "{id}: attack_damage amount {dmg}, documented {}",
                paxel_dmg + bonus
            );
            let got_speed = float_after(&text, "\"speed\":")
                .unwrap_or_else(|| panic!("{id}: no tool speed stamped"));
            assert!(
                (got_speed - f64::from(speed)).abs() < 1e-4,
                "{id}: tool speed {got_speed}, documented {speed}"
            );
        }
    }

    fn recipe_text(rel: &str) -> String {
        let path = format!("{}/data/mekanismtools/{rel}", env!("CARGO_MANIFEST_DIR"));
        std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("{path}: {e}"))
    }

    /// Whitespace-free form, so asserts do not depend on the generator's
    /// indent (pattern rows' spaces are the only casualty).
    fn squash(text: &str) -> String {
        text.chars().filter(|c| !c.is_whitespace()).collect()
    }

    #[test]
    fn the_banner_shield_recipes_decorate_each_material_shield() {
        // The jar's one `mekanismtools:banner_shield` custom recipe
        // (MekBannerShieldRecipe: one banner + one bare mek shield, the
        // banner's pattern layers and base colour copied onto the
        // shield) is carried as one vanilla
        // `crafting_special_shielddecoration` recipe per material
        // shield, mirroring vanilla's own shield_decoration recipe.
        for (material, _, _) in MATERIALS {
            let rel = format!("recipe/banner_shield_{material}.json");
            let text = squash(&recipe_text(&rel));
            for want in [
                "\"type\":\"minecraft:crafting_special_shielddecoration\"",
                "\"banner\":\"#minecraft:banners\"",
                "\"category\":\"misc\"",
            ] {
                assert!(text.contains(want), "{rel}: missing {want} in {text}");
            }
            let shield = format!("mekanismtools:{material}_shield");
            let want_target = format!("\"target\":\"{shield}\"");
            assert!(
                text.contains(&want_target),
                "{rel}: missing {want_target} in {text}"
            );
            let want_result = format!("\"id\":\"{shield}\"");
            assert!(
                text.contains(&want_result),
                "{rel}: missing result {want_result}"
            );
        }
    }

    #[test]
    fn armour_pieces_carry_trim_select_definitions_and_models() {
        // The jar's 240 `*_trim` models (24 pieces x 10 trim materials,
        // layer1 = the vanilla palette sprite for that material) become
        // one `minecraft:select` item definition per armour piece on
        // `minecraft:trim_material`, mirroring vanilla 26.3's own
        // armour definitions (jar order, fallback = the plain model).
        let trim_materials = [
            "quartz",
            "iron",
            "netherite",
            "redstone",
            "copper",
            "gold",
            "emerald",
            "diamond",
            "lapis",
            "amethyst",
        ];
        for (material, _, _) in MATERIALS {
            for (slot, _) in ARMOUR_SLOTS {
                let piece = format!("{material}_{slot}");
                let def_path = format!(
                    "{}/assets/mekanismtools/items/{piece}.json",
                    env!("CARGO_MANIFEST_DIR")
                );
                let text = squash(
                    &std::fs::read_to_string(&def_path)
                        .unwrap_or_else(|e| panic!("{def_path}: {e}")),
                );
                for want in [
                    "\"type\":\"minecraft:select\"",
                    "\"property\":\"minecraft:trim_material\"",
                ] {
                    assert!(text.contains(want), "{piece}: missing {want} in {text}");
                }
                let fallback = format!(
                    "\"fallback\":{{\"model\":\"mekanismtools:item/{piece}\",\"type\":\"minecraft:model\"}}"
                );
                assert!(
                    text.contains(&fallback),
                    "{piece}: missing fallback {fallback} in {text}"
                );
                // Cases appear in the jar's trim_type order.
                let mut at = 0usize;
                for mat in trim_materials {
                    let case = format!(
                        "\"model\":{{\"model\":\"mekanismtools:item/{piece}_{mat}_trim\",\"type\":\"minecraft:model\"}},\"when\":\"minecraft:{mat}\""
                    );
                    let found = text
                        .find(&case)
                        .unwrap_or_else(|| panic!("{piece}: missing trim case {case} in {text}"));
                    assert!(found >= at, "{piece}: trim case {mat} out of order");
                    at = found;
                    let model_path = format!(
                        "{}/assets/mekanismtools/models/item/{piece}_{mat}_trim.json",
                        env!("CARGO_MANIFEST_DIR")
                    );
                    let model = squash(
                        &std::fs::read_to_string(&model_path)
                            .unwrap_or_else(|e| panic!("{model_path}: {e}")),
                    );
                    for want in [
                        "\"parent\":\"minecraft:item/generated\"",
                        &format!("\"layer0\":\"mekanismtools:item/{material}/{slot}\""),
                        &format!("\"layer1\":\"minecraft:trims/items/{slot}_trim_{mat}\""),
                    ] {
                        assert!(
                            model.contains(want),
                            "{model_path}: missing {want} in {model}"
                        );
                    }
                }
            }
        }
    }

    #[test]
    fn advancements_and_translations_are_carried() {
        // The jar's 6 advancements (single inventory_changed criteria
        // over any-of item lists) and its lang files (79 carried of
        // the jar's 80: ry_UA.json is an empty {} the packer refuses
        // as a non-plain path; en_us/fr_fr/ja_jp/zh_cn complete at
        // 800 keys, the rest partial) are carried as data files.
        let root = env!("CARGO_MANIFEST_DIR");
        for (id, parent, icon, first_item) in [
            (
                "alternate_armor",
                "mekanism:materials",
                "osmium_chestplate",
                "mekanismtools:bronze_helmet",
            ),
            (
                "alternate_tools",
                "mekanism:materials",
                "osmium_pickaxe",
                "mekanismtools:bronze_pickaxe",
            ),
            (
                "not_enough_shielding",
                "mekanism:materials",
                "osmium_shield",
                "mekanismtools:bronze_shield",
            ),
            (
                "better_than_netherite",
                "mekanismtools:alternate_armor",
                "refined_obsidian_chestplate",
                "mekanismtools:refined_obsidian_helmet",
            ),
            (
                "loved_by_piglins",
                "mekanismtools:alternate_armor",
                "refined_glowstone_chestplate",
                "mekanismtools:refined_glowstone_helmet",
            ),
            (
                "paxel",
                "mekanism:root",
                "diamond_paxel",
                "mekanismtools:wood_paxel",
            ),
        ] {
            let path = format!("{root}/data/mekanismtools/advancement/{id}.json");
            let text =
                squash(&std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("{path}: {e}")));
            for want in [
                format!("\"parent\":\"{parent}\""),
                "\"trigger\":\"minecraft:inventory_changed\"".to_owned(),
                format!("\"id\":\"mekanismtools:{icon}\""),
                format!("\"{first_item}\""),
                format!("\"advancements.mekanismtools.{id}.title\""),
            ] {
                assert!(text.contains(&want), "{id}: missing {want} in {text}");
            }
        }
        let lang_dir = format!("{root}/assets/mekanismtools/lang");
        let mut files: Vec<String> = std::fs::read_dir(&lang_dir)
            .unwrap_or_else(|e| panic!("{lang_dir}: {e}"))
            .filter_map(|e| {
                let name = e.ok()?.file_name().to_string_lossy().into_owned();
                name.ends_with(".json").then_some(name)
            })
            .collect();
        files.sort();
        assert_eq!(files.len(), 79, "lang files: {files:?}");
        // Spot read-backs per locale (exact key counts are asserted by
        // gen_content.py --check against the jar census).
        // Raw jar bytes escape non-ASCII as \uXXXX; match the bytes.
        for (name, sword, title) in [
            ("en_us.json", "Steel Sword", "More Armor Types!"),
            ("de_de.json", "Stahlschwert", r"Mehr R\u00fcstungstypen!"),
            ("fr_fr.json", r"\u00c9p\u00e9e en acier", "Plus d'armures !"),
            (
                "ja_jp.json",
                r"\u92fc\u9244\u306e\u5263",
                r"\u3088\u308a\u591a\u304f\u306e\u7a2e\u985e\u306e\u9632\u5177",
            ),
            (
                "zh_cn.json",
                r"\u94a2\u5251",
                r"\u66f4\u591a\u6837\u7684\u76d4\u7532\uff01",
            ),
        ] {
            let text = std::fs::read_to_string(format!("{lang_dir}/{name}"))
                .unwrap_or_else(|e| panic!("{name}: {e}"));
            for want in [
                format!("\"item.mekanismtools.steel_sword\":\"{sword}\""),
                format!("\"advancements.mekanismtools.alternate_armor.title\":\"{title}\""),
            ] {
                assert!(text.contains(&want), "{name}: missing {want}");
            }
        }
    }

    #[test]
    fn refined_glowstone_armour_is_piglin_safe() {
        // Upstream ItemRefinedGlowstoneArmor.makesPiglinsNeutral ->
        // true for every stack. At this pin the same answer is the
        // #minecraft:piglin_safe_armor tag (wearing_gold() any() over
        // worn stacks), so the four glowstone pieces join that tag.
        let path = format!(
            "{}/data/minecraft/tags/item/piglin_safe_armor.json",
            env!("CARGO_MANIFEST_DIR")
        );
        let text =
            squash(&std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("{path}: {e}")));
        for slot in ["helmet", "chestplate", "leggings", "boots"] {
            let want = format!("\"mekanismtools:refined_glowstone_{slot}\"");
            assert!(text.contains(&want), "piglin_safe_armor: missing {want}");
        }
    }

    #[test]
    fn the_materials_carry_the_jars_harvest_tiers() {
        let gate = |material: &str| {
            INCORRECT_FOR
                .iter()
                .find(|(m, _)| *m == material)
                .map(|(_, tag)| *tag)
                .unwrap()
        };
        assert_eq!(gate("lapis_lazuli"), "#minecraft:incorrect_for_stone_tool");
        assert_eq!(gate("bronze"), "#minecraft:incorrect_for_iron_tool");
        assert_eq!(gate("osmium"), "#minecraft:incorrect_for_iron_tool");
        assert_eq!(
            gate("refined_glowstone"),
            "#minecraft:incorrect_for_diamond_tool"
        );
        assert_eq!(gate("steel"), "#minecraft:incorrect_for_diamond_tool");
        assert_eq!(
            gate("refined_obsidian"),
            "#minecraft:incorrect_for_netherite_tool"
        );
        assert_eq!(INCORRECT_FOR.len(), MATERIALS.len());
    }

    #[test]
    fn a_paxel_keeps_its_component_tools_remaining_durability_fraction() {
        // Upstream PaxelRecipe.assemble scales the paxel's own maximum
        // durability by the component stacks' remaining fraction and
        // truncates (MathUtils.clampToInt casts to int).
        let half = [(500, 250), (500, 250), (500, 250)];
        assert_eq!(paxel_durability(1000, &half), Some(500));
        let fresh = [(500, 0), (500, 0), (500, 0)];
        assert_eq!(paxel_durability(1000, &fresh), Some(1000));
        // One broken component leaves the other two's share:
        // 1000 * (0 + 500 + 500) / 1500 = 666.67 -> 666 (truncated).
        let one_broken = [(500, 500), (500, 0), (500, 0)];
        assert_eq!(paxel_durability(1000, &one_broken), Some(666));
        // Uneven damage truncates too:
        // 1000 * (250 + 250 + 101) / 1500 = 400.67 -> 400.
        let uneven = [(500, 250), (500, 250), (500, 399)];
        assert_eq!(paxel_durability(1000, &uneven), Some(400));
        // Every component used up -> no paxel.
        let broken = [(500, 500), (500, 500), (500, 500)];
        assert_eq!(paxel_durability(1000, &broken), None);
        // Nothing damageable -> upstream's all-fresh early return, the
        // crafted stack as it is.
        assert_eq!(paxel_durability(1000, &[]), Some(1000));
        // Vanilla wood: 118 from 59-max tools, half used -> 118*90/177 = 60.
        let wood = [(59, 29), (59, 29), (59, 29)];
        assert_eq!(paxel_durability(118, &wood), Some(60));
    }

    #[test]
    fn the_eleven_paxel_recipes_are_the_mods_own_kind_with_their_tools() {
        // The jar's `mekanismtools:paxel` recipes are carried as the port's
        // own crafting kind (a shaped grid whose assemble scales the result
        // by the component tools' remaining durability). Each file keeps the
        // jar's pattern/key/result and adds the item members and the
        // documented maximum durability the kind reads.
        fn check(rel: &str, tools: [&str; 3], rod: (&str, &str), result: &str, max: i32) {
            let text = squash(&recipe_text(rel));
            let kind = "\"type\":\"mekanismtools:paxel\"";
            assert!(text.contains(kind), "{rel}: not the paxel kind: {text}");
            let pattern = "\"pattern\":[\"APS\",\"R\",\"R\"]";
            assert!(text.contains(pattern), "{rel}: pattern changed: {text}");
            for (slot, item) in [("A", tools[0]), ("P", tools[1]), ("S", tools[2])] {
                let uses = max / 2;
                let want = format!("\"{slot}\":{{\"item\":\"{item}\",\"max_damage\":{uses}}}");
                assert!(text.contains(&want), "{rel}: missing {want} in {text}");
            }
            let want = format!("\"R\":{{\"items\":[\"{}\"],\"tag\":\"{}\"}}", rod.1, rod.0);
            assert!(text.contains(&want), "{rel}: missing {want} in {text}");
            let head = format!("\"result\":{{\"count\":1,\"id\":\"{result}\"");
            let want = format!("{head},\"max_damage\":{max}}}");
            assert!(text.contains(&want), "{rel}: missing {want} in {text}");
        }
        fn check_modded(material: &str, max: i32) {
            let rel = format!("recipe/{material}/tools/paxel.json");
            let axe = format!("mekanismtools:{material}_axe");
            let pick = format!("mekanismtools:{material}_pickaxe");
            let shovel = format!("mekanismtools:{material}_shovel");
            let rod = if material == "steel" {
                ("c:ingots/iron", "minecraft:iron_ingot")
            } else {
                ("c:rods/wooden", "minecraft:stick")
            };
            let result = format!("mekanismtools:{material}_paxel");
            check(&rel, [&axe, &pick, &shovel], rod, &result, max);
        }
        fn check_vanilla(prefix: &str, tier: &str, max: i32) {
            let rel = format!("recipe/{prefix}_paxel.json");
            let axe = format!("minecraft:{tier}_axe");
            let pick = format!("minecraft:{tier}_pickaxe");
            let shovel = format!("minecraft:{tier}_shovel");
            let result = format!("mekanismtools:{prefix}_paxel");
            let rod = ("c:rods/wooden", "minecraft:stick");
            check(&rel, [&axe, &pick, &shovel], rod, &result, max);
        }
        check_modded("bronze", 750);
        check_modded("lapis_lazuli", 256);
        check_modded("osmium", 2048);
        check_modded("refined_glowstone", 768);
        check_modded("refined_obsidian", 8192);
        check_modded("steel", 1000);
        check_vanilla("wood", "wooden", 118);
        check_vanilla("stone", "stone", 262);
        check_vanilla("iron", "iron", 500);
        check_vanilla("gold", "golden", 64);
        check_vanilla("diamond", "diamond", 3122);
        // The netherite paxel stays the smithing transform it already was.
        let netherite = squash(&recipe_text("recipe/netherite_paxel.json"));
        let smithing = "\"type\":\"minecraft:smithing_transform\"";
        let base = "\"base\":\"mekanismtools:diamond_paxel\"";
        assert!(
            netherite.contains(smithing) && netherite.contains(base),
            "netherite paxel smithing recipe changed: {netherite}"
        );
    }
}
