//! Mekanism: Tools for Horizon — slice 1, the 72 items (data tier).
//!
//! One flat SDK package (mod API 0.2): the 72 items, their models, textures,
//! equipment layers, language file, recipes and tags are the carried `assets/`
//! and `data/` here, and this crate is the package's code half. The data rules
//! live in [`runtime`], the port's pure module; [`paxel`] is the one crafting
//! recipe kind, registered below.
//!
//! Every item is declared in `data/mekanismtools/horizon/item/*.json` as a copy
//! of a 26.3 vanilla template, and the game builds the item from that
//! declaration. The `mekanismtools:paxel` recipe type is the jar's own: the
//! kind's `assemble` scales a made paxel's damage by its component tools'
//! remaining durability, as upstream's `PaxelRecipe` does.
pub mod runtime;

mod paxel;

use mod_api::{self, Hooks};

/// The mod. The macro boxes one `Default` instance for the session; this port
/// keeps no state, so the struct is empty.
#[derive(Default)]
struct Mod;

#[mod_api::horizon_mod]
impl Hooks for Mod {
    fn register(&self, r: &mut dyn mod_api::Registrar, _: &mod_api::RegistrationContext) {
        let kind = paxel::PaxelKind::new(r);
        r.register_crafting_recipe_serializer("mekanismtools:paxel", kind);
    }
}
