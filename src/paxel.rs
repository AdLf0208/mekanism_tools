//! The `mekanismtools:paxel` crafting recipe kind.
//!
//! Upstream `PaxelRecipe` is a shaped recipe whose `assemble()` scales the made
//! paxel's damage by the component tools' remaining durability. At this pin a
//! mod's crafting serializer is a `CraftingRecipeKind`
//! (`horizon-mod-vocab/src/parts/crafting_recipes.rs`), whose `matches` and
//! `assemble` receive the owned grid, so the rule is the port's own recipe type
//! instead of a shaped translation (the 0.2.3 carry).
use std::collections::BTreeMap;

use mod_api::serde_json::{self, Map, Value};
use mod_api::{
    CraftingGrid, CraftingRecipeCodec, CraftingRecipeKind, ItemKey, ItemStack, Registrar, Wire,
};

use crate::runtime;

/// The registered `mekanismtools:paxel` kind.
pub struct PaxelKind {
    /// Every item the carried paxel recipes name, resolved at registration:
    /// decoding and assembling never touch the registry again.
    items: BTreeMap<String, ItemKey>,
}

impl PaxelKind {
    /// Resolve the items the paxel recipes name through `r`: the material
    /// tools, the vanilla tools, the two rod items and the paxel results.
    pub fn new(r: &mut dyn Registrar) -> Self {
        let mut ids: Vec<String> = Vec::new();
        for (material, _, _) in runtime::MATERIALS {
            for kind in ["axe", "pickaxe", "shovel", "paxel"] {
                ids.push(format!("mekanismtools:{material}_{kind}"));
            }
        }
        for (prefix, tier) in runtime::VANILLA_PAXELS {
            for kind in ["axe", "pickaxe", "shovel"] {
                ids.push(format!("minecraft:{tier}_{kind}"));
            }
            ids.push(format!("mekanismtools:{prefix}_paxel"));
        }
        for id in ["minecraft:stick", "minecraft:iron_ingot"] {
            ids.push(id.to_owned());
        }
        let mut items = BTreeMap::new();
        for id in ids {
            let key = r.item_key(&id);
            items.insert(id, key);
        }
        Self { items }
    }

    /// The process-local key of an item id the recipes name.
    fn resolve(&self, id: &str) -> Result<ItemKey, String> {
        self.items
            .get(id)
            .copied()
            .ok_or_else(|| format!("paxel recipe names unresolved item {id}"))
    }

    /// The grid's stacks for the first matching orientation (plain, then
    /// mirrored), one per non-space pattern cell, in pattern order.
    fn aligned<'a>(
        &self,
        value: &PaxelRecipe,
        grid: &'a CraftingGrid,
    ) -> Option<Vec<&'a ItemStack>> {
        let (left, top, width, height) = bounds(grid)?;
        let pattern_width = value.pattern[0].len() as u32;
        let pattern_height = value.pattern.len() as u32;
        if (width, height) != (pattern_width, pattern_height) {
            return None;
        }
        for mirror in [false, true] {
            if let Some(stacks) = self.orientation(value, grid, (left, top), mirror) {
                return Some(stacks);
            }
        }
        None
    }

    /// One orientation: pattern cells against the grid box, mirroring columns
    /// as vanilla's shaped matching does.
    fn orientation<'a>(
        &self,
        value: &PaxelRecipe,
        grid: &'a CraftingGrid,
        at: (u32, u32),
        mirror: bool,
    ) -> Option<Vec<&'a ItemStack>> {
        let (left, top) = at;
        let stride = grid.width as usize;
        let mut stacks = Vec::new();
        for (y, row) in value.pattern.iter().enumerate() {
            for (x, symbol) in row.chars().enumerate() {
                let x = if mirror { row.len() - 1 - x } else { x };
                let index = (top as usize + y) * stride + left as usize + x;
                let stack = grid.cells.get(index).and_then(Option::as_ref);
                if symbol == ' ' {
                    if stack.is_some() {
                        return None;
                    }
                    continue;
                }
                let stack = stack?;
                let ingredient = value.key.iter().find(|key| key.symbol == symbol)?;
                let known = ingredient
                    .items
                    .iter()
                    .any(|id| self.items.get(id).copied() == Some(stack.item()));
                if !known {
                    return None;
                }
                stacks.push(stack);
            }
        }
        Some(stacks)
    }
}

/// One carried `mekanismtools:paxel` recipe.
#[derive(Clone, Debug, PartialEq, Wire)]
pub struct PaxelRecipe {
    /// Pattern rows, one string per row; a space is an empty cell.
    pattern: Vec<String>,
    /// The ingredients, one per pattern symbol.
    key: Vec<PaxelIngredient>,
    /// Item id of the paxel this recipe makes.
    result: String,
    /// How many paxels it makes (the jar says one).
    count: u32,
    /// The made paxel's maximum durability (its declaration's max_damage).
    result_max: u32,
}

/// One symbol of a paxel pattern.
#[derive(Clone, Debug, PartialEq, Wire)]
pub struct PaxelIngredient {
    /// The pattern character this ingredient fills.
    symbol: char,
    /// Every item id it accepts (a tag's members are listed).
    items: Vec<String>,
    /// One item's maximum durability; 0 when it is not damageable.
    max_damage: u32,
}

/// The bounding box of the grid's non-empty cells: `(left, top, width, height)`.
fn bounds(grid: &CraftingGrid) -> Option<(u32, u32, u32, u32)> {
    let mut left = u32::MAX;
    let mut top = u32::MAX;
    let mut right = 0;
    let mut bottom = 0;
    for y in 0..grid.height {
        for x in 0..grid.width {
            let index = (y * grid.width + x) as usize;
            if grid.cells.get(index).is_some_and(|cell| cell.is_some()) {
                left = left.min(x);
                top = top.min(y);
                right = right.max(x);
                bottom = bottom.max(y);
            }
        }
    }
    (left != u32::MAX).then(|| (left, top, right - left + 1, bottom - top + 1))
}

impl CraftingRecipeKind for PaxelKind {
    type Value = PaxelRecipe;

    fn codec(&self) -> Option<CraftingRecipeCodec<Self::Value>> {
        Some(CraftingRecipeCodec::wire())
    }

    fn decode(&self, json: &str) -> Result<Self::Value, String> {
        let body: Value =
            serde_json::from_str(json).map_err(|error| format!("invalid JSON: {error}"))?;
        let pattern = body["pattern"]
            .as_array()
            .ok_or("missing pattern")?
            .iter()
            .map(|row| row.as_str().map(str::to_owned))
            .collect::<Option<Vec<_>>>()
            .ok_or("pattern rows must be strings")?;
        if pattern.is_empty() || pattern.iter().any(|row| row.len() != pattern[0].len()) {
            return Err("pattern rows must be non-empty and equally long".into());
        }
        let key = body["key"].as_object().ok_or("missing key")?;
        let mut ingredients = Vec::new();
        for (symbol, spec) in key {
            let mut chars = symbol.chars();
            let one = (chars.next(), chars.next());
            let (Some(symbol), None) = one else {
                return Err(format!("key symbol {symbol:?} is not one character"));
            };
            let mut items: Vec<String> = Vec::new();
            if let Some(item) = spec["item"].as_str() {
                items.push(item.to_owned());
            }
            for item in spec["items"].as_array().into_iter().flatten() {
                let Some(item) = item.as_str() else {
                    return Err(format!("key {symbol:?}: items entries must be strings"));
                };
                if !items.iter().any(|known| known.as_str() == item) {
                    items.push(item.to_owned());
                }
            }
            if items.is_empty() {
                return Err(format!("key {symbol:?} names no items"));
            }
            for item in &items {
                self.resolve(item)?;
            }
            let max_damage = spec["max_damage"].as_u64().unwrap_or(0);
            let max_damage = u32::try_from(max_damage)
                .map_err(|_| format!("key {symbol:?}: max_damage is too large"))?;
            ingredients.push(PaxelIngredient {
                symbol,
                items,
                max_damage,
            });
        }
        if ingredients.is_empty() {
            return Err("missing key".into());
        }
        let result = &body["result"];
        let id = result["id"].as_str().ok_or("missing result.id")?;
        self.resolve(id)?;
        let count = result["count"].as_u64().unwrap_or(1);
        let count = u32::try_from(count).map_err(|_| "result.count is too large")?;
        if !(1..=99).contains(&count) {
            return Err(format!("result.count {count} is outside 1..=99"));
        }
        let max = result["max_damage"]
            .as_u64()
            .ok_or("missing result.max_damage (the paxel's durability)")?;
        let result_max = u32::try_from(max).map_err(|_| "result.max_damage is too large")?;
        if result_max == 0 {
            return Err("result.max_damage must be positive".into());
        }
        Ok(PaxelRecipe {
            pattern,
            key: ingredients,
            result: id.to_owned(),
            count,
            result_max,
        })
    }

    fn write(&self, value: &Self::Value) -> Result<String, String> {
        let key = value
            .key
            .iter()
            .map(|ingredient| {
                let entry = serde_json::json!({
                    "items": ingredient.items,
                    "max_damage": ingredient.max_damage,
                });
                (ingredient.symbol.to_string(), entry)
            })
            .collect::<Map<String, Value>>();
        let body = serde_json::json!({
            "pattern": value.pattern,
            "key": key,
            "result": {
                "id": value.result,
                "count": value.count,
                "max_damage": value.result_max,
            },
        });
        serde_json::to_string(&body).map_err(|error| error.to_string())
    }

    fn matches(&self, value: &Self::Value, grid: CraftingGrid) -> bool {
        self.aligned(value, &grid).is_some()
    }

    fn assemble(&self, value: &Self::Value, grid: CraftingGrid) -> Option<ItemStack> {
        let stacks = self.aligned(value, &grid)?;
        let symbols = value
            .pattern
            .iter()
            .flat_map(|row| row.chars())
            .filter(|symbol| *symbol != ' ');
        let mut components = Vec::new();
        for (symbol, stack) in symbols.zip(stacks) {
            let ingredient = value.key.iter().find(|key| key.symbol == symbol)?;
            if ingredient.max_damage == 0 {
                continue;
            }
            components.push((ingredient.max_damage, stack.damage()));
        }
        let kept = runtime::paxel_durability(value.result_max, &components)?;
        let mut result = ItemStack::of(self.resolve(&value.result).ok()?);
        result.set_count(value.count).ok()?;
        let damage = value.result_max - kept;
        if damage > 0 {
            result.set_damage(damage);
        }
        Some(result)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use mod_api::__private::parts_installation;

    fn steel_kind() -> PaxelKind {
        let mut items = BTreeMap::new();
        let mut add = |id: &str, slot: u32| {
            items.insert(id.to_owned(), parts_installation::item_key(slot));
        };
        add("mekanismtools:steel_axe", 1);
        add("mekanismtools:steel_pickaxe", 2);
        add("mekanismtools:steel_shovel", 3);
        add("mekanismtools:steel_paxel", 4);
        add("minecraft:iron_ingot", 5);
        PaxelKind { items }
    }

    fn stack(port: &PaxelKind, id: &str, damage: u32) -> ItemStack {
        let mut stack = ItemStack::of(port.items[id]);
        if damage > 0 {
            stack.set_damage(damage);
        }
        stack
    }

    /// The steel grid: A P S on top, the rod under P twice.
    fn grid(port: &PaxelKind, damage: [u32; 3], rod: &str) -> CraftingGrid {
        let mut cells = vec![None; 9];
        cells[0] = Some(stack(port, "mekanismtools:steel_axe", damage[0]));
        cells[1] = Some(stack(port, "mekanismtools:steel_pickaxe", damage[1]));
        cells[2] = Some(stack(port, "mekanismtools:steel_shovel", damage[2]));
        cells[4] = Some(stack(port, rod, 0));
        cells[7] = Some(stack(port, rod, 0));
        CraftingGrid::new(3, 3, cells).expect("the steel grid")
    }

    fn steel_recipe(port: &PaxelKind) -> PaxelRecipe {
        let path = format!(
            "{}/data/mekanismtools/recipe/steel/tools/paxel.json",
            env!("CARGO_MANIFEST_DIR")
        );
        let json = std::fs::read_to_string(&path).expect("the steel paxel recipe");
        port.decode(&json).expect("it decodes")
    }

    #[test]
    fn the_steel_recipe_matches_and_scales_the_component_tools() {
        let port = steel_kind();
        let value = steel_recipe(&port);
        let rod = "minecraft:iron_ingot";
        assert!(port.matches(&value, grid(&port, [0, 0, 0], rod)));
        let fresh = port.assemble(&value, grid(&port, [0, 0, 0], rod));
        let fresh = fresh.expect("fresh tools assemble");
        assert_eq!(fresh.item(), port.items["mekanismtools:steel_paxel"]);
        assert_eq!(fresh.damage(), 0);
        let half = grid(&port, [250, 250, 250], rod);
        let damaged = port
            .assemble(&value, half)
            .expect("half-damaged tools assemble");
        assert_eq!(damaged.damage(), 500);
        let broken = grid(&port, [500, 500, 500], rod);
        assert_eq!(port.assemble(&value, broken), None);
    }

    #[test]
    fn a_wrong_ingredient_or_shape_does_not_match() {
        let port = steel_kind();
        let value = steel_recipe(&port);
        let mut wrong = grid(&port, [0, 0, 0], "minecraft:iron_ingot");
        wrong.cells[0] = Some(stack(&port, "minecraft:iron_ingot", 0));
        assert!(!port.matches(&value, wrong));
        let empty = CraftingGrid::new(2, 2, vec![None; 4]).expect("an empty 2x2");
        assert!(!port.matches(&value, empty));
    }

    #[test]
    fn the_pattern_matches_mirrored_like_vanilla_shaped_recipes() {
        let port = steel_kind();
        let value = steel_recipe(&port);
        let mut mirrored = grid(&port, [0, 0, 0], "minecraft:iron_ingot");
        mirrored.cells.swap(0, 2);
        assert!(port.matches(&value, mirrored));
    }

    #[test]
    fn the_value_round_trips_through_write() {
        let port = steel_kind();
        let value = steel_recipe(&port);
        let written = port.write(&value).expect("it writes");
        assert_eq!(port.decode(&written).expect("it re-decodes"), value);
    }
}
