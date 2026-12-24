# Mekanism: Tools — Horizon port (slice 1)

Mekanism: Tools 10.7.19.85 (MIT, `mekanism/Mekanism`) carried into one flat
Horizon SDK package (`api = "0.2"`) for **Minecraft Java 26.4.1** on Horizon
`ee172b7` / horizon-mixins `4b21053b`.

**Class `content`, tier `data`** — a carry-over: 72 items (6 Mekanism materials
× 7 tools + 4 armour slots, plus the six vanilla paxels) declared from 26.3
vanilla item templates (repinned to 26.4.1), with the jar's own models,
textures, language file, recipes and tags. No block entities, no renderers, no
hooks; the one Part is the `mekanismtools:paxel` crafting recipe kind.

- `horizon-mod.toml` — the manifest and the only identity (`id`, `version`,
  `api = "0.2"`, `side`, `capabilities`, the exact `[native]` pins).
- `assets/`, `data/` — the carried content (393 files), byte-identical to the
  retired `content/` tree: item declarations, models, textures, equipment
  layers, lang, recipes, tags, creative tab.
- `src/lib.rs` — the one `impl Hooks`; it registers the `mekanismtools:paxel`
  crafting recipe kind and nothing else.
- `src/paxel.rs` — that kind: the jar's paxel recipes (a material's own axe,
  pickaxe and shovel plus two rods) and the `assemble` rule that scales a made
  paxel by the component tools' remaining durability.
- `src/runtime.rs` — the pure rules and the item census (families, template
  map, harvest tiers, equipment ids, paxel rule shape, the durability scaling),
  with its tests.
- `tools/gen_content.py` — regenerates `assets/` and `data/` from the pack jar
  and checks the Rust census against it (`--check`).
- `tools/unit.sh` — the offline ladder (fmt, tests, clippy, content check).
- `tools/e2e.sh`, `tools/craft_check.py` — the in-game scenario (needs a
  launcher-built game; see `notes.md`).
- `FINDINGS.md` — what the jar says about the families, the tiers, the recipes
  and what the port deliberately leaves out.
- `notes.md` — scope, template map and deviations, gaps, verification table and
  the `## Migration to the SDK format` record.

`mekanismtools.hmod` in this directory is the delivered package.
The retired `.hnmod` tree (mixin plan, `compatibility.json`, the old `content/`
manifest and package, the old Cargo manifest and tooling) is kept as evidence at
`../_shared/evidence/mekanismtools/retired-hnmod-0.1.0/`.

**Local-only** until the maintainer approves publishing (see `LICENSE`).

The ladder runs hosted (GitHub Actions, Tier G primary) on
`test/github-actions-mekanismtools` via `ports/tools/gh-slice.sh`: fmt, the
tests, clippy, the package build twice (byte-identical), `horizon-mod check`,
`horizon-mod fits` against the campaign pin, and the in-game e2e with its
inverted SELFTEST leg. `python3 tools/gen_content.py --check` stays the local
content-carry check (it compiles nothing).
