# Mekanism: Tools — port notes (slice 1: the 72 items, data tier)

Ported from **Mekanism: Tools 10.7.19.85** (`mekanism/Mekanism`, **MIT**), the
exact ATM10 jar `MekanismTools-1.21.1-10.7.19.85.jar` (size 526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc` = the Modrinth `10.7.19.85` file and
the pack's `licence-precheck.csv` row; provenance, hashes and what the jar
registers in [`carry-work/SOURCE.md`](../_shared/carry-work/mekanismtools/SOURCE.md)).

**LOCAL-ONLY** until the maintainer approves publishing (ARCHITECTURE.md §8).
MIT is licence rank 0 (permissive); the approval is still required.

Pin **Horizon `1d63e0a5a37a7a708eb0b32b49bf0dfeb28ed8a9`** (`game.rs`
`64813cf4…f80f`), **horizon-mixins `5a64af938ec86b00d53d16a408aabc0038fb3e57`**
(schema 6).

Status: **ported** — a content-only `.hmod` carrying all **72 items** the jar
registers, verified in-game (register, equip, attack, mine, craft, tags,
unknown ids), with the no-`--dev-mod` negative control on the delivered package.

**Format 0.2.0 (2026-11-18):** the delivered unit is now one flat SDK package
(`horizon-mod.toml` with `api = "0.2"`, the content at the package root and one
`impl Hooks` in `src/lib.rs`). The in-game evidence below is the 0.1.0 `.hnmod`
bundle's; see `## Migration to the SDK format` for what changed, the package
facts and the missing 0.2.0 in-game run.

## Class + tier, approach, licence

- **Class `content`, tier `data`** (`ports/ledger.csv`, from
  `ports/_shared/source-map/atm10-sources.csv`), **add-on** of `mekanism`
  (parent `ported-partial`; the jar requires `mekanism [10.7.19]`).
- **Approach: carry-over** (`horizon/docs/modpacks.md` §Tiers/§4). A data-tier
  mod ships assets/data and registry declarations, **no behaviour code**:
  - the 72 items are declared in `data/mekanismtools/horizon/item/*.json` from
    **26.3 vanilla item templates**;
  - the jar's own models, textures, lang, recipes and tags are carried into
    their 26.3 formats;
  - `mixins/mekanismtools/runtime.rs` is a **test-only census** (zero
    `[[injection]]`s): it pins the families, the template map, the harvest tiers,
    the armour equipment ids and the paxel rule shape the generator writes. A
    data-tier port needs no hook, and this pin warns `dead_code` for a module
    with no injection, so the module lives under `#[cfg(test)]` (AGENT_MOD_
    STRUCTURE.md §4).
- **Why now:** licence-first queue — MIT (rank 0), `content`/`data`, an
  add-on whose parent is already `ported-partial`, and a mechanical carry with
  a real in-game oracle. `precheck-mod.py mekanismtools` → dispatchable, jar
  licence MIT (rank 0).

## Slice boundary (what this slice is, and is not)

**In:** every item of the jar — 6 materials × 7 tool kinds, 6 materials × 4
armour slots, the 6 vanilla paxels — their models, item definitions, textures,
armour equipment layers, lang, the 65 recipes that can load, and the item tags.
**Out:** the mod's Java behaviour (the client half), per-material stat numbers,
trim overlays, the shield's custom renderer and its blocking property, the two
custom recipe types, the advancements and the translations. Gaps below.

## Template map (each choice has evidence)

Tool tier = the jar's own block tag `data/mekanismtools/tags/block/
incorrect_for_<material>_tool.json` (FINDINGS §2); armour class = the nearest
documented defence total (FINDINGS §3, project wiki "Armor"); paxel = the
material's pickaxe template plus the axe/shovel rules.

| Material | Tool template | Armour template | Documented armour (defence/toughness) → vanilla |
|---|---|---|---|
| `bronze` | `iron` | `diamond` | 18/4 → diamond 20/8 |
| `lapis_lazuli` | `stone` | `golden` | 9/0 → gold 11/0 |
| `osmium` | `iron` | `diamond` | 21/12 → diamond 20/8 |
| `refined_glowstone` | `diamond` | `diamond` | 20/0 → diamond 20/8 |
| `refined_obsidian` | `netherite` | `netherite` | 30/20 → netherite 20/12 |
| `steel` | `diamond` | `diamond` | 20/8 → diamond 20/8 (exact) |

Vanilla paxels use their own material (`wooden`, `stone`, `iron`, `golden`,
`diamond`, `netherite` templates).

**Deviations this mapping accepts (recorded, not hidden):**

1. **Durability, mining speed, attack damage, armour points, toughness and
   enchantability are the template's, not the mod's.** *(Closed in 0.2.2 —
   see "Per-material stats stamped (0.2.2)" below: the documented figures
   are now stamped as item components on all 72 declarations and read back
   parsed in game.)* Originally: upstream's numbers live in its Java
   material classes; §3 of ARCHITECTURE.md already rules that tool stats
   are read from the **item** here (`items.rs:1135`, `:1156`) and the
   faithful per-stack `break_speed` hook is pending. Because every item id
   has fixed stats, a later slice *can* stamp the documented figures as
   components (`minecraft:max_damage`, `minecraft:tool`,
   `minecraft:attribute_modifiers`); this slice deliberately did not,
   because the jar carries no data for them and the wiki is an older
   version's table. The known deltas were: lapis armour +2 defence;
   bronze armour +2 defence/+4 toughness; osmium armour −1 defence/−4
   toughness; glowstone +8 toughness; obsidian −10 defence/−8 toughness;
   tool durability/speed per FINDINGS §3. Two residues remain: a sword's
   template tool rules (cobweb etc.) are kept because upstream sword
   mining is not tier-speed based, and refined-glowstone piglin neutrality
   has no component/tag read at this pin (`blocked(...)`, deviation 2).
2. **No piglin-neutral or knockback-resistance behaviour is reproduced.** Upstream
   gives refined-glowstone armour piglin neutrality and refined-obsidian armour
   knockback resistance; netherite's template brings 40 % knockback resistance
   and fire-resistant items to refined obsidian only.
3. **A paxel's attack damage is its pickaxe template's**, not upstream's
   (between a sword and an axe). Its *mining* is faithful: the `minecraft:tool`
   rule union covers pickaxe + axe + shovel at the template's speed, and
   `minecraft:block_transformer: minecraft:axe` gives the axe's right-click
   actions.
4. **Armour worn layers are the mod's own** (`assets/mekanismtools/equipment/
   <material>.json` + `textures/entity/equipment/{humanoid,humanoid_leggings}/
   <material>.png`, mapped from `textures/models/armor/<material>_layer_{1,2}.png`),
   but with no trim overlay.
5. **Shields render as vanilla shields.** Their plate texture and blocking model
   need `RenderMekanismShieldItem` and a custom item-model property.

## Carried vs skipped (from the jar)

| Carried | Count |
|---|---|
| item declarations (`data/mekanismtools/horizon/item/*.json`) | 72 |
| creative tab (`creative_tab/all.json`) | 1 |
| 26.3 item definitions (`assets/mekanismtools/items/*.json`) | 72 (66 plain + 6 vanilla shield definitions) |
| item models (`models/item/*.json`, `overrides` dropped) | 66 |
| textures (`textures/item/**`) | 66 |
| armour equipment assets + layers | 6 + 12 textures |
| lang (`en_us.json`, 800 keys) | 1 |
| recipes | 65 (60 shaped, 4 vanilla-nugget cooking, 1 netherite smithing) |
| item tags | `minecraft` 18 files, `c` 6 files (incl. `c:block/mineable/paxel`), `mekanismtools` block gates 6 files |
| hand-written convention tags | `c:rods/wooden` → `minecraft:stick`, `c:gems/lapis` → `minecraft:lapis_lazuli` |

| Skipped | Why |
|---|---|
| 11 `mekanismtools:paxel` recipes | **carried in 0.2.3** as shaped recipes (see "Paxel crafting carried (0.2.3)"); at slice 1 they were skipped because the custom type has no vanilla reader |
| 1 `mekanismtools:banner_shield` recipe | custom type |
| 10 `mekanism:nugget_*` smelting/blasting recipes | the result item does not exist in the parent port yet (the gold/iron nugget ones **are** carried: vanilla results) |
| 240 `*_trim` armour models | their `layer1` textures do not exist in 26.3 (a single `*_trim.png` per piece now) |
| 6 `*_shield_blocking` models, `entity/shield/*.png`, `atlases/shield_patterns.json` | need the client half; the atlas file is `minecraft`-namespace |
| 6 advancements, 80 non-English lang files, `logo.png`, `pack.mcmeta` | not needed by the slice |
| no loot tables exist | the mod adds no blocks |

## Hooks

**None.** Zero `[[injection]]`s — this is the data shape. The bundle is the pure
census module with its 8 tests (see `mixins/mekanismtools/horizon-mixin.toml`).

## Behaviour verified in-game (fail-capable)

The e2e (`tools/e2e.sh`) on the shared unmodded `1d63e0a5` game with
`--dev-mod content/`, The End arena, y=80. The dragon is **frozen, not killed**
(the win-screen fix below), and every input phase asserts
`state.screen == "playing"` before it clicks.

1. **72/72** items `/give`-able (two batches of 36);
2. the creative tab `mekanismtools:all` lists exactly the 72 in generator order,
   and no undeclared `mekanismtools:` id is in any tab;
3. **24/24** armour pieces equip by right-click into their own slot
   (head/chest/legs/feet) and read back from `ctl inventory`;
4. **attack differential**: `steel_sword` removes **6.888** hp from a zombie,
   `minecraft:stick` **0.940** (the sword's `minecraft:attribute_modifiers` +
   weapon component are applied; the stick is the control);
5. `steel_pickaxe` breaks stone in **6 ticks**, drops cobblestone, and the held
   stack wears **exactly 1**;
6. **paxel vs pickaxe on an oak log**: paxel **13 ticks** (axe rule), pickaxe
   **times out at 16 ticks** with the log still standing (the differential);
   paxel breaks dirt in **2 ticks** (shovel rule);
7. item tags answer through `execute if items`: pickaxe in
   `#minecraft:pickaxes`, sword in `#minecraft:swords`, helmet in
   `#minecraft:head_armor`, and the pickaxe is *not* in `#minecraft:swords`;
8. recipes: **3 lapis + 2 sticks → 1 lapis pickaxe** (and reaches the
   inventory), **5 lapis → 1 lapis helmet**, with four empty controls
   (2 lapis with a gap, 3 coal, 3 lapis + 2 iron ingots, the helmet window
   shifted one cell);
9. unknown ids refused (`mekanismtools:not_a_tool`, `mekanismtools:steel_paxel_extra`).

### Harness fix: the win screen (2026-11-10)

The first default leg failed on the very first armour equip:

```
FAIL: use-item failed for mekanismtools:bronze_helmet:
  {"error":"the win screen is open; close it first (close, or click-button)"}
```

Cause: the harness killed the ender dragon during arena setup, which arms the
exit portal. The only thing that opens the WinScreen in a game (besides
`ctl credits`) is the `WIN_GAME` event, which the server sends to a player inside
an End exit portal — and that screen (poem/credits) swallows every click.
Closing it is not a fix either: `WinScreen.onFinished` sends `PERFORM_RESPAWN`,
so the player is respawned in the Overworld and the arena is gone.

The harness now removes the cause and guards every input:

1. `launch` no longer kills the dragon. It freezes it
   (`data merge entity @e[type=ender_dragon,limit=1] {NoAI:1b,Silent:1b}`) and
   moves it 4 km away (`tp … 4096 128 4096`), then **fails** the run if a dragon
   is still within 64 blocks. The exit portal — and so the win screen — is never
   spawned, and the dragon cannot attack the survival phases
   (`ender dragons within 64 blocks after the neutralisation: []` in the log).
2. `ensure_playing` runs before every input phase, before each of the 24
   `use-item` equips and before the selftest equip. It names the open screen
   (`ctl state` / `ctl screen`), closes it (`ctl close`; `ctl respawn` for the
   death screen) up to three times, and hard-fails naming the screen if it will
   not close. Because a closed WinScreen respawns the player, a close that
   moved them puts them back at the End arena and re-verifies the floor at
   `0,79,0`.
3. `assert_playing` is a hard error on any open screen, so a regression reads
   "a 'win' screen is open before the equip of mekanismtools:bronze_helmet",
   never a silent `use-item` failure.

The older `VALIDATION.md` note that the harness "kills the dragon, then
`ctl close`" is superseded by this fix. Evidence: `e2e-default.log`
(2026-11-10, PASS + `EXIT:0`) and `e2e-selftest.log` (FAIL + `EXIT:1`).

Negative control on the delivered package (`tools/hmod-load.sh`): the `.hmod`
registers the four sampled items, its helmet equips and its paxel breaks a log;
**the same world without `--dev-mod` refuses all four ids** and wears nothing.

Skills: superpowers/using-superpowers,writing-plans,systematic-debugging,verification-before-completion; BeautifulRust/none (no Rust change: the 2026-11-11 rebuild only re-ran the package build, the ladder and the e2e legs)

## Verification

Pin **`1d63e0a5a37a7a708eb0b32b49bf0dfeb28ed8a9`**, mixins
**`5a64af938ec86b00d53d16a408aabc0038fb3e57`** (schema 6). Every step ran
through `ports/tools/build-slot.sh` (`CARGO_INCREMENTAL=0`, no bare `cargo`, no
`--target-dir`); the e2e/hmod legs used the pin-matched shared binaries
(`ports/_shared/bin/horizon-1d63e0a5/`). Logs:
[`ports/_shared/evidence/mekanismtools/`](../_shared/evidence/mekanismtools/).

| Step | Command (through the slot runner) | Result |
|---|---|---|
| content ↔ jar | `python3 tools/gen_content.py --check` | `content tree matches the jar census`; `Rust census: 72 item ids match the jar` |
| fmt | `cargo fmt --all -- --check` | exit 0 (`fmt.log`) |
| runtime tests | `cargo test --locked --offline` | **8 passed**, 0 failed (`runtime.log`) |
| runtime lints | `cargo clippy --all-targets --locked --offline -- -D warnings` | exit 0, **0 warnings** (`clippy.log`) |
| stage | `tools/horizon.py stage --horizon …/horizon-1d63e0a` | exit 0, 92 s (`stage.log`) |
| check | `tools/horizon.py check` | `cargo_exit: 0`, **0 warnings** (`horizon-check-cargo.log`) |
| embedded test | `tools/horizon.py test` | `test result: ok. **8 passed**; 0 failed; 1240 filtered` (`horizon-test-cargo.log`) |
| content package | `cargo-horizon-mod build` in `content/` | exit 0, **166,572 B**, 394 entries, `horizon-mod check` `{"ok":true,…}` (`hmod-build.log`, `hmod-check.json`) |
| reproducible | two clean rebuilds + `sha256sum` (2026-11-11) | **both = the delivered** `53c7e40e…faa` |
| e2e default | `build-slot.sh e2e … -- tools/e2e.sh` | **PASS, `EXIT:0`**, runner `exit 0` (`e2e-default.log`) |
| e2e selftest | `SELFTEST=1 build-slot.sh e2e …` | **FAIL, `EXIT:1`** as required (`e2e-selftest.log`) |
| `.hmod` load | `build-slot.sh run --step e2e -- tools/hmod-load.sh` | **PASS, `EXIT:0`** with the no-`--dev-mod` control (`hmod-load.log`) |
| log checker | `check-e2e-logs.py mekanismtools --strict` | `logs=2 ok=2 missing-exit=0 bad-exit=0`, exit 0 |

### Rebuild 2026-11-11 (stale-artifact job)

`upstream_ready.py` reported *“artifact older than the port's sources — rebuild
it (2026-11-09 12:11 < 2026-11-10 05:04)”*. The comparison is by mtime, and the
content bytes had not changed since the first build, so this job re-derived the
package and proved it rather than editing anything:

- two clean builds (`rm -rf content/target/horizon-mod` before each, through the
  slot runner, `CARGO_INCREMENTAL=0`) both produce **166,572 B / 394 entries /
  `53c7e40e52459f542b96cf0587d837cbac822cfbacdc20f6f249aedf43fa7caa`** — the
  delivered file was already correct and is now copied from this run
  (`hmod-build.log`), with `cargo-horizon-mod check --json` `{"ok":true,…}`;
- `cargo-horizon-mod build` is the port's only packaging step; the census crate
  is test-only and has no `[[injection]]`, so there is **no `.hnmod`** to rebuild
  (a data-tier port ships the `.hmod`; the code bundle arrives with a later
  slice that needs behaviour);
- the publish tree (`ports/_shared/horizon-mods/publish/mekanismtools/`) is
  byte-identical to `content/` and its `registry.toml` already names
  `53c7e40e…`, so **no sha refresh was needed**; its description still carries
  the old "steel sword deals the same damage as a stick / do not publish"
  paragraph and is the orchestrator's to update before submission;
- `upstream_ready.py mekanismtools` now reports **only** the parent blocker
  (“add-on whose required parent(s) __manual__, mekanism are not in the
  registry”) — the stale-artifact reason is gone.

### Deliverables

| File | Size | SHA-256 | Entries |
|---|---:|---|---:|
| `content/mekanismtools.hmod` | 166,572 B | `53c7e40e52459f542b96cf0587d837cbac822cfbacdc20f6f249aedf43fa7caa` | 394 |

The `.hnmod` is **not** shipped: this is a data-tier port with no injection, and
the census module exists to make the content testable (`cargo test`), not to add
behaviour. When a later slice needs code (the client half for shield plate
textures, or stamped per-material stats), it ships `mekanismtools.hnmod` beside
`content/` — one file per registry project means it cannot ship both today.

## Gaps (next slices)

1. **Per-material stat numbers** — **closed in 0.2.2** (see "Per-material
   stats stamped (0.2.2)" below). Residues: glowstone piglin neutrality
   — **closed in 0.2.7** via the `#minecraft:piglin_safe_armor` tag (see
   "Piglin neutrality carried (0.2.7)" below) — and the sword's template
   cobweb rules (upstream sword mining is not tier-speed based, so
   there is nothing to stamp).
2. **The 55 recipes whose ingredient tag has no member** (`c:ingots/steel`,
   `bronze`, `osmium`, `refined_glowstone`, `refined_obsidian`): they load with
   an empty ingredient and never match until the parent port registers those
   ingots (mekanism gap 6). Lapis recipes craft today (the two `c:` tags are
   written by hand). **Osmium half closed (evidence-only slice, 2026-12-11 —**
   see "Osmium cross-mod recipes" below): the parent's delivered package
   registers `mekanism:ingot_osmium` under `c:ingots/osmium`, and the 10
   osmium shaped recipes craft with both packages installed. The remaining
   **45 recipes** (`steel`, `bronze`, `refined_glowstone`,
   `refined_obsidian`) stay gap 2: the parent zip registers no such ingots
   (verified in the delivered 0.2.21 and 0.2.22 packages, 2026-12-11;
   re-verified against the current delivered 0.2.22 bytes in the
   gap2metals slice below — still all four absent).
3. **Paxel crafting** — **closed in 0.2.3** (see "Paxel crafting carried
   (0.2.3)" below): all 11 `mekanismtools:paxel` recipes are carried as
   shaped recipes. Residue: `blocked(paxel-assemble-durability-scaling)` —
   recombining damaged tools yields a fresh paxel, not upstream's
   proportionally damaged one.
4. **Shields**: the banner-on-shield recipe is **carried in 0.2.4** (see
   "Banner-shield crafting carried (0.2.4)" below). Residue audited in
   0.2.5's successor slice (see "Shield client-half audit" below): the
   plate texture and the raised-shield pose are pin-blocked with precise
   symbols; the blocking switch itself is live via vanilla's
   `minecraft:using_item` condition. Shields still render with the vanilla
   oak plate, and a raised mek shield takes the sword BLOCK pose.
5. **Armour trims** (240 models) — **closed in 0.2.5** (see "Armour trims
   carried (0.2.5)" below): one `minecraft:select` definition per piece over
   the jar's 240 trim models, proven in the smithing table.
6. **Advancements** (6) and **translations** (80 lang files) — **closed in
   0.2.6** (see "Advancements + translations carried (0.2.6)" below): all
   six advancements grant on their criteria; 79 of 80 locales carried
   (`ry_UA.json` is an empty `{}` the packer refuses as a non-plain
   path). Residue: three advancements hang under `mekanism:root` /
   `mekanism:materials`, which the parent port does not carry yet —
   they grant by trigger but have no tree placement until the parent
   lands them.
7. **Refined-glowstone piglin neutrality / refined-obsidian knockback
   resistance** are upstream code behaviour, not data (deviation 2).
8. **The parent mod's content** is still mostly unported: these tools cannot be
   crafted from Mekanism ingots until mekanism's ore-processing chain exists.

## Provenance (upstream analysis)

No repository clone was read for this slice: the jar carries the whole data
half, every behaviour claim is a 26.3 vanilla template or a public wiki figure,
and no Java was opened (the class files were counted, never parsed). Public
sources used and recorded in [`FINDINGS.md`](FINDINGS.md) §3:
`https://wiki.aidancbrady.com/wiki/Armor` (defence/toughness per set) and the
per-set pages (`Osmium_Armor`, `Lapis_Lazuli_Armor`, `Steel_Armor`,
`Refined_Obsidian_Armor`, `Bronze_Armor`, `Glowstone_Armor`) for per-slot
durability. Licence evidence: the jar's `META-INF/neoforge.mods.toml`, the
Modrinth version `10.7.19.85` file hash, and the pack's `modlist.json` entry.

## Reviewer repairs (2026-11-11) — PR review items and what changed


Each item below is quoted from `ports/_shared/horizon-mods/reviews/pr-*-mekanismtools.md` (the review is the specification), with what this repair did about it.

- **Reviewer:** [P1] MIT notice not in the bundle
  **Repair:** The content build now carries `data/mekanismtools/license/{license,notice}.txt` (`tools/stamp_license.py`, called by the packaging step), so the downloaded `.hmod` holds the notice and the original copyright.
- **Reviewer:** [P2] missing survival paxel recipes
  **Repair:** Disclosed in the description: the eleven non-netherite paxels have no recipe (`tools/gen_content.py` drops them) and the netherite paxel needs the diamond one, so they are creative/give only.
- **Reviewer:** parent requirement not disclosed
  **Repair:** The description now names Mekanism as required, says 55 of the 65 recipes need it (10 work standalone) and keeps the merge-order note.
- **Reviewer:** registry artifact delivery
  **Repair:** **Staging (orchestrator, not ours)**: the artifact is not in registry release/staging as `<sha256>.<ext>`; the orchestrator answers it with `horizon-mods#686` (no write access to the registry's releases). Every repackaged artifact below has a fresh sha256 for that re-push, and the author release must be re-uploaded from the port repository.

Skills: superpowers/using-superpowers,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices

## Migration to the SDK format (0.2.0, 2026-11-18)

Horizon's mod-API merge (#16941, launcher ≥ 0.2.70, PR #17992) retired `.hnmod`: the registry
closed every `.hnmod` submission on 2026-11-18 with one reason, and an `.hnmod` no longer loads.
The unit is now **one flat `.hmod`** — content, native code, or both. This port is the **data-tier**
case of that migration: its written evidence was already data (`assets/`, `data/`), its retired
bundle had no injection, and the only code it owns is a test-only census.

Pins for this migration: nightly **`0b14f8acfd97fa2c750e42795249dcc981178ca4`** (2026-11-18,
`package_format` 6, `content_api` "0.2"), mixins **`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**,
launcher 0.2.78, `cargo-horizon-mod` from `horizon-rust/horizon@main` (`448cd693`). The SDK is
cached in-tree at `../_shared/sdk/0b14f8a/` and copied into `.horizon/sdk/` (gitignored) for
offline builds. Reference recipes: `imfast` (the original twelve steps), `enderstorage`,
`naturesaura` and — same family — `mekanismgenerators`, the first content+code migration.

**This is a first publication.** The 0.1.0 `.hnmod` content bundle was reviewed in PR #673
(changes requested, never merged), so no published version is superseded; the changelog says so
below. Licence unchanged: **MIT**, rank 0, read from the jar
(`META-INF/neoforge.mods.toml`, `licence-precheck.csv` row
`mekanismtools,True,True,MIT,MIT,MekanismTools-1.21.1-10.7.19.85.jar,MIT,,MIT,0,permissive,True,`), and
**local-only until the maintainer approves publishing** — the migration changes the format, not
that ruling.

### The line that makes this a migration and not a rewrite

`src/runtime.rs` is `mixins/mekanismtools/runtime.rs` **byte-identical**: `cp`, then `cmp` exit 0,
SHA-256 `e355bad90d3131700599d631c7c0bd944fd2fda46bc611baef62eaad298a49ea` on the retired file, on
`src/runtime.rs` and on the packaged entry (`unzip -p mekanismtools.hmod src/runtime.rs`;
`evidence/mekanismtools/sdk-runtime-sha256.txt`). Its **8 tests were green before any glue
existed** — `src/lib.rs` held only `pub mod runtime;` and the run answered
`running 8 tests … 8 passed; 0 failed` (`sdk-runtime-first.log`) — and they are green with the glue
too (`sdk-test.log`). `cargo fmt --check` does not want to touch the file, which is what lets it
stay byte-identical.

### File map (0.1.0 → 0.2.0)

| 0.1.0 path | Now | Evidence |
|---|---|---|
| `mixins/mekanismtools/runtime.rs` | `src/runtime.rs`, copied with `cp` and `cmp`-checked | `retired-hnmod-0.1.0/mixins/mekanismtools/runtime.rs` |
| `mixins/mekanismtools/horizon-mixin.toml` (1 `[[module]]`, **0 `[[injection]]`**) | no plan; `pub mod runtime;` at the crate root | `retired-hnmod-0.1.0/mixins/` |
| `content/assets/` (223 files) | `assets/` | same bytes, 223/223 |
| `content/data/` (170 files) | `data/` | same bytes, 170/170 |
| `content/horizon-mod.toml` (content-only manifest, `api = "0.2"`) | the root `horizon-mod.toml` (identity + `[native]`) | `retired-hnmod-0.1.0/content/` |
| `content/mekanismtools.hmod` (168,015 B, 396 entries, sha256 `0cd30ee5…f4990` — the 2026-11-11 rebuild that added the two licence copies) | not a second package: content and code are one file now | `retired-hnmod-0.1.0/content/` |
| `compatibility.json` (horizon `1d63e0a5`, mixins `5a64af93`, `game.rs` hash) | `[native]` game/horizon/mixins in the manifest | `retired-hnmod-0.1.0/` |
| `rust-toolchain.toml` | gone: the pinned commit and the launcher decide the toolchain | `retired-hnmod-0.1.0/` |
| old `Cargo.toml` (`[lib] path = "mixins/…"`) + `Cargo.lock` | new `Cargo.toml` (one dependency, `horizon-mod-api` from `.horizon/sdk/`) | `retired-hnmod-0.1.0/` |
| `tools/horizon.py` (stage/check/test/build), `tools/stamp_license.py`, `tools/hmod-load.sh` | gone: the SDK ladder replaces the first two; the third's shared-game `--dev-mod` route does not exist for a native package (the control is `CONTROL_GAME` in `tools/e2e.sh`) | `retired-hnmod-0.1.0/tools/` |

**Kept and updated:** `tools/gen_content.py` (now writes `assets/` + `data/` at the package root,
generates no manifest, and clears only its own paths), `tools/unit.sh` (the SDK ladder),
`tools/e2e.sh` (launcher-built game + `CONTROL_GAME`), `tools/craft_check.py`, `tools/items.json`,
`FINDINGS.md`, `README.md`, `VALIDATION.md`, `notes.md`, `LICENSE`, `LICENSE-NOTICE.md`.
**Retired into evidence, not deleted:** the whole list in the table above.

### Carried content: byte-identical, all 393 files

A SHA-256 list of the retired `content/` (393 carried files, `content-baseline.sha256`) was taken
**before** the move; after it, the package's `assets/` + `data/` compare equal file for file:
`baseline=393 now=393 missing=0 extra=0 changed=0`. The carry tool proves the same thing
independently — `python3 tools/gen_content.py --check` regenerates the tree from the pack jar and
answers `content tree matches the jar census` / `Rust census: 72 item ids match the jar`
(`sdk-content-carry.log`), with the real 26.3 resources.

**No `data/mekanismtools/license/` copies any more.** 0.1.0 stamped `LICENSE` and
`LICENSE-NOTICE.md` into `data/` because a content-only `.hmod` had no other route; the SDK package
packs `LICENSE` and `LICENSE-NOTICE.md` at its root, so the review's [P1] ("include the MIT notice
in the distributed bundle") is satisfied by the file itself. Both entries are in the archive.

### The wire: one `[[module]]`, zero `[[injection]]`, nothing lost

| 0.1.0 | 0.2.0 | Mapped? |
|---|---|---|
| `[[module]] runtime` → `crates/horizon-client/src/game.rs`, injected as `crate::game::mekanismtools` | `pub mod runtime;` — an ordinary module of this crate | **yes**, same file, same tests |
| `[[injection]]` blocks | none existed, so none to map | **0 hooks, 0 gaps** |
| 72 item registrations | `data/mekanismtools/horizon/item/*.json` (content, unchanged) | **yes** |
| the creative tab, tags, recipes, models, textures, lang | `data/` + `assets/` (unchanged) | **yes** |

`src/lib.rs` therefore holds one `#[mod_api::horizon_mod] impl Hooks for Mod {}` with no methods.
That emptiness is the data-tier shape, not an omission: a mod's items come from its declarations,
and the crate exists so the census is compiled and tested and so the package is a native `.hmod`
the launcher can build. A later slice that needs behaviour (per-material stats, or the client half
that draws the shields' plates) adds methods or Parts there without moving any content.

### Manifest mapping

| 0.1.0 | 0.2.0 |
|---|---|
| `[mod] id = "mekanismtools"` | `id = "mekanismtools"` (also the resource namespace) |
| `[mod] version = "10.7.19"` | `version = "0.2.0"` — the port's version; a resubmission is always a new version |
| `[mod] priority = 100` | gone; ordering is `#[listener(priority = …)]` on a hook |
| `[compatibility] horizon_revision = "1d63e0a5…"` | `[native] horizon = "0b14f8acfd97fa2c750e42795249dcc981178ca4"` (40 hex) |
| mixins `5a64af938ec86b00d53d16a408aabc0038fb3e57` (bundle) | `[native] mixins = "e59da9094f0c2fdda6c627fe9eff22dec6a906f0"` — **it moved** |
| game 26.3 (template manifest) | `[native] game = "26.3"` |
| `[[module]] runtime` | no plan section (`pub mod runtime;`) |
| content manifest: `api = "0.2"`, `side = "both"`, `capabilities = ["registries"]` | the same three at the root, beside `[native]` |
| — | `license`, `homepage`, `issues` (kept in the **packed** manifest, checked with `unzip -p`) |

### Package (measured)

| Field | Value |
|---|---|
| file | `mekanismtools.hmod` (port root; built at `target/horizon-mod/mekanismtools.hmod`) |
| bytes | **176,051** |
| SHA-256 | `8819f044fc83cf273ed8439fc2f572bf4d838d500c3b956071692c698cbdf3f5` |
| entries | **401**: `horizon-mod.toml`, `Cargo.toml`, `LICENSE`, `LICENSE-NOTICE.md`, `README.md`, `uses.json`, `src/lib.rs`, `src/runtime.rs`, 223 under `assets/`, 170 under `data/` |
| `Cargo.lock` inside? | **no** (`rm -f Cargo.lock` right before the build; 0 entries) |
| reproducible? | **yes** — two clean builds (`rm -rf target/horizon-mod` between them) byte-identical, 176,051 B / `8819f044…` both (`sdk-build.log`, `sdk-build-second.log`, `sdk-reproducible.txt`) |
| registry check | `mekanismtools 0.2.0 (native-mod, format native-1/0b14f8ac…/e59da909…, for 26.3)`, 176,051 B, **EXIT 0** (`sdk-check.log`) — machine form `{"ok":true,…,"size":176051,"version":"0.2.0"}` (`sdk-check-json.log`) |
| fits the pinned build | `Mekanism: Tools:` / `0b14f8a  made for`, **EXIT 0** (`sdk-fits.log`) |

`uses.json` is the migration's own summary of the code half: **6 entries** —
`macro:horizon_mod`, `trait:Hooks`, `capability:registries`, and the API vocabulary the macro's
generated dispatch references (`capability:horizon:items`, `trait:ResourceHandler`,
`type:ItemResource`). **No hook and no method of this port's is in it**, which is exactly what a
zero-injection census should report (`sdk-uses-from-package.json`).

### The ladder (all inside slot leases, `CARGO_INCREMENTAL=0`, no `--target-dir`)

The runner runs a forwarded job **in the port directory**, so every step below used `--port .`
from inside the port and no `cd` (trap 4).

| Step | Command | Result |
|---|---|---|
| runtime tests, before the glue | `cargo test --offline` (`src/lib.rs` = `pub mod runtime;`) | **8 passed**, 0 failed (`sdk-runtime-first.log`) |
| tests, with the glue | `cargo test --offline` | **8 passed**, 0 failed (`sdk-test.log`) |
| the census can fail | the same crate with one `ITEMS` id renamed, in `target/mutant/` | **2 failed** — `steel_sword is missing`, `ITEMS must be the table-derived census` (`sdk-mutant-test.log`) |
| the carry can fail | one item declaration's template changed, `gen_content.py --check` | `differs data/mekanismtools/horizon/item/steel_sword.json`, exit 1 (`sdk-mutant-carry.log`) |
| lints | `cargo clippy --all-targets --offline -- -D warnings` | exit 0, **0 warning/error lines** (`sdk-clippy.log`) |
| formatting | `cargo fmt --check` (**not** `--all`) | exit 0 (`sdk-fmt.log`) |
| carry | `python3 tools/gen_content.py --check` | `content tree matches the jar census` (`sdk-content-carry.log`) |
| package | `rm -f Cargo.lock && cargo horizon-mod build` | `SDK 0b14f8a … in ./.horizon/sdk`, `Built ./target/horizon-mod/mekanismtools.hmod` (`sdk-build.log`) |
| check / fits | `cargo horizon-mod check` / `fits … --build nightly` | both EXIT 0 (quoted above) |
| entries | `unzip -l mekanismtools.hmod` | 401 files (`sdk-entries.txt`) |
| in-game | `tools/e2e.sh` | **not run**: `horizon-launcher` is not installed, so no game carries this package (gap 9; `sdk-e2e-not-run.log` shows the script's refusal, `exit=64`) |

### Traps this port adds to the recipe

1. **A data-tier `runtime.rs` can be `#[cfg(test)]` all the way down.** This one is one
   `mod tests` block from line 24 to the end, so in a non-test build `pub mod runtime;` is an empty
   module: no `dead_code`, no `uses.json` entry, and the tests still run. Do not "fix" the
   emptiness — the census is a test, not the mod's behaviour.
2. **The old content generator wiped its whole output root.** With `content/` replaced by the
   package root, its `for child in out.iterdir(): rmtree` would have deleted `src/`, the manifest,
   `LICENSE` and the delivered `.hmod`. `tools/gen_content.py` now clears exactly the six paths it
   owns (`GENERATED`) and writes `assets/` + `data/` beside the sources.
3. **A root `.toml` that is not the manifest refuses the build.** `rust-toolchain.toml` had to move
   to evidence even though it is not a `.rs` file: the packer's own rule
   (`horizon-mod-package/src/manifest.rs`: a name ending `.rs`, or `.toml` other than
   `horizon-mod.toml`, outside `src/`, `assets/`, `data/` and the root documents) answers
   `unexpected package path: <name>`. Read from the tool's source before the first build rather
   than measured — which is why it is the one trap here with no failing log.
4. **`build-slot.sh run` executes in the port directory when the job is forwarded.** Running
   `bash -c 'cd ports/mekanismtools && cargo test'` from the campaign root answered
   `cd: ports/mekanismtools: No such file or directory`; the SDK ladder runs `--port .` from inside
   the port, with no `cd`.
5. **`license`/`homepage`/`issues` are legal manifest fields at this tool build.** The recipe's
   trap 7 says they are stripped; the packed manifest keeps all three, so the check that matters is
   `unzip -p mekanismtools.hmod horizon-mod.toml`, and the trap text is now known to be stale.
6. **`check --json` reports `"capabilities":[]` and `"side":null` for a native package** with
   `capabilities = ["registries"]` and `side = "both"` in the manifest. That is the checker's
   report shape (`mekanismgenerators` records the same for `side` in its trap 9), not a manifest
   error.
7. **Rewrite `README.md` before the final build.** It is a root document, so the packer includes it
   and its bytes are in the hash: the first build of this port was 175,575 B, and the same sources
   with the rewritten README are 176,051 B. Everything not packed (`notes.md`, `FINDINGS.md`,
   `tools/`, `target/`) can change afterwards without touching the artifact.
8. **The delivered `.hmod` can sit at the package root.** The packer skips it (not a source file,
   not a `.toml`), so `cp target/horizon-mod/mekanismtools.hmod .` does not poison the next build —
   unlike the retired format, where `content/` held the deliverable as a second package.
9. **A native package has no `--dev-mod` control leg.** `tools/hmod-load.sh` loaded the old content
   `.hmod` on a shared unmodded game; a native package is compiled into the client, so the negative
   control is a second launcher-built binary (`CONTROL_GAME=`) where the ids must be unknown.
10. **A mutant compile belongs under the port's `target/`, not `/tmp`.** The 7.5 GB tmpfs filled at
    `rustc-LLVM ERROR: IO failure on output stream: No space left on device`; the fail-capability
    runs above used `target/mutant/` (disposed with `target/` at the end of the job).

### Gaps after the migration

The behaviour gaps 1–8 above are unchanged (per-material stats, the 55 parent-dependent recipes,
paxel crafting, shields, trims, advancements/translations, piglin neutrality and knockback
resistance, the parent's own content). The migration adds record-level ones:

9. **No in-game run at 0.2.0.** `horizon-launcher` is not installed here, and an SDK package is
    compiled **into** the client by it, so no game carries this package. `tools/e2e.sh` was
    rewritten for that launch (`GAME=`, optional `CONTROL_GAME=`, `SELFTEST=1` kept, no
    `--dev-mod`) and was **not run**; the 0.1.0 runs remain the behaviour's evidence —
    `e2e-default.log` (PASS + `EXIT:0`), `e2e-selftest.log` (FAIL + `EXIT:1`), `hmod-load.log` — and
    they are the same scenario, the same 393 carried files and a byte-identical `runtime.rs`.
    **The first thing a 0.2.0 run must confirm** is the one claim no offline check covers: that the
    72 declarations make the items exist with the package compiled in (the scenario's first phase,
    `72/72` gives), and that `CONTROL_GAME` refuses them.
10. **`upstream_ready.py` still reads the retired layout** and reports
    `content-only port with no .hmod delivered`, `no .hmod/.hnmod delivered in the port`,
    `no compatibility.json`. The deliverable exists and `check` accepts it; the tool needs the SDK
    layout (orchestrator tooling, not this job's file).
11. **The e2e's control client defaults to the `1d63e0a5` shared `horizon-ctl`.** A 0.2.0 run must
    pass `CTL=` built from the same SDK build as `GAME` if the protocol differs; the script says so
    at the top.

## Upstream defects fixed

None found in this migration. Nothing about the carried data, the declarations, the tags or the
recipes changed: 393 files, byte for byte. The 0.1.0 carry is where the port chose its deviations
(`## Slice boundary`, `## Template map` above) and where reviewer items were repaired; the
migration only moved them into the new package.

### Changelog (0.2.0) — first publication

> **0.2.0 — first publication, as an SDK `.hmod`.** Horizon's mod-API merge (launcher ≥ 0.2.70)
> retired the `.hnmod` container; this is Mekanism: Tools rebuilt in the one-file format, so
> version 0.2.0 is the first published release (an earlier 0.1.0 bundle was reviewed in #673 and
> never merged — nothing is superseded). What changed for `api = "0.2"`: one flat
> `mekanismtools.hmod` now carries the code *and* the content — `horizon-mod.toml` with
> `api = "0.2"`, `side = "both"`, `capabilities = ["registries"]` and exact `[native]` pins
> (Horizon `0b14f8ac`, mixins `e59da909`, 26.3), the 72 item declarations and the mod's own
> models, textures, equipment layers, lang, 65 recipes and tags at the package root, and
> `src/lib.rs` with the one `impl mod_api::Hooks` — empty, because a data-tier port has no
> behaviour hook. `src/runtime.rs`, the 72-item census and its 8 tests, is byte-identical to the
> retired module and its tests were green before the glue existed. The mixin plan, the
> compatibility file, the embedded second package, `rust-toolchain.toml` and the staging tools are
> gone; `tools/gen_content.py` regenerates the carried tree at the new root and proves it unchanged.
> Package: 401 entries, **176,051 B**, sha256
> `8819f044fc83cf273ed8439fc2f572bf4d838d500c3b956071692c698cbdf3f5`, `check` and `fits` exit 0,
> two clean builds byte-identical. Same 72 items and the same limitations as before: an add-on that
> needs Mekanism for 55 of its recipes, paxels creative/give only, template stats, vanilla shields.
> No 0.2.0 in-game run: the launcher is not installed in this environment.

Skills: superpowers/using-superpowers,brainstorming,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-port,rust-review

## Per-material stats stamped (0.2.2, 2026-12-11)

Gap 1 closed. The documented per-material figures are stamped as item
components on all 72 declarations (`data/mekanismtools/horizon/item/*.json`,
generated by `tools/gen_content.py` from its `STATS` table) and proven in
game with parsed read-backs. Pin **Horizon
`11cd4438f756aa5ed1fb90802dfde0cf7a9e38be` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**.

**Source of the table.** Upstream source at tag `v1.21.1-10.7.19.85`
(commit `a00109e4856fd38b9c5b3dd7f22ce4a59cd65a80`, the tag matching the
pack jar's version/SHA-1), read for behaviour only:
`material/impl/<Material>MaterialDefaults.java` per material, the per-kind
defaults in `material/BaseMekanismMaterial.java` (sword +3/−2.4, shovel
+1.5/−3.0, pickaxe +1/−2.8, hoe −bonus/`bonus−3`, paxel axe+1/−2.4 at
2×uses), `material/VanillaPaxelMaterial.java` for the six vanilla paxels,
and `ToolsArmorMaterials.java` for armour wiring. A tool's total attack
damage is its kind modifier plus the material bonus. These shipped-source
armour durabilities **differ from the older wiki table in FINDINGS §3**
(e.g. steel helmet/chest/legs/boots are 220/320/300/260 here, not the
wiki's 440/640/600/520) — measured source at the jar's tag wins.

| Material | Uses | Speed | Bonus | Ench. | Shield | Axe dmg mod/spd | Tough. | KB/piece |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| bronze | 375 | 7 | 2 | 10 | 403 | 7 / −3.0 | 1 | 0 |
| lapis_lazuli | 128 | 9 | 1 | 32 | 224 | 4 / −2.9 | 0 | 0 |
| osmium | 1,024 | 4 | 4 | 14 | 672 | 8 / −3.3 | 3 | 0.1 |
| refined_glowstone | 384 | 15 | 2 | 20 | 381 | 6 / −2.9 | 0 | 0 |
| refined_obsidian | 4,096 | 12 | 8 | 18 | 1,680 | 7 / −2.9 | 5 | 0.2 |
| steel | 500 | 8 | 3 | 16 | 448 | 7 / −3.0 | 2 | 0 |

Armour durability/defence per slot (helmet/chestplate/leggings/boots):
bronze 198/288/270/234 (3/7/6/2), lapis 110/160/150/130 (1/4/3/1),
osmium 330/480/450/390 (4/8/6/3), glowstone 187/272/255/221 (3/8/6/3),
obsidian 825/1,200/1,125/975 (6/12/8/5), steel 220/320/300/260 (3/8/6/3).
Vanilla paxels stamp 2×tier uses at tier speed/enchantability with their
documented paxel damage.

**Pin surface verdicts (11cd443).** Declarations patch template components
(`horizon-mod-package/src/content.rs:796` — "A 26.3 data component patch
over the template's"; `check_components` restricts only `max_stack_size`/
`rarity` to fields, and the pin's own test stamps `max_damage` +
`attribute_modifiers`), so every stat stamps in data, no hook needed
(data tier preserved):

- `minecraft:max_damage` — stamped: tool uses, paxel 2×uses, shield
  durability, armour per-slot durability.
- `minecraft:tool` — stamped for mining tools and paxels (documented
  speed, the mod's own `incorrect_for_<material>_tool` gate). A sword
  keeps its template tool rules: upstream sword mining (cobweb etc.) is
  not tier-speed based, so there is no documented speed to stamp.
- `minecraft:attribute_modifiers` — stamped: attack damage/speed totals
  per kind; armour points, toughness, and knockback resistance
  (osmium 0.1, obsidian 0.2 per piece) for armour.
- `minecraft:enchantable` — stamped with the material enchantability
  (shields included, per the shield item class's override).
- `minecraft:repairable` — stamped with the upstream repair tag
  (`#c:ingots/<material>`, `#c:gems/lapis`); empty until the parent ingots
  register (gap 2, same as the 55 recipes).
- Refined-glowstone piglin neutrality: `blocked(no piglin-neutrality
  component/tag read at pin)` — deviation 2 stands for that one behaviour.
  Obsidian knockback resistance now stamps from the documented figure
  (the netherite template's coincidentally-equal 0.1 is replaced by 0.2).

**TDD.** New census test `declarations_stamp_the_documented_per_material_stats`
(reads all 72 declarations, asserts every stamp against the table above)
failed first on the 0.2.1 tree — `bronze_axe: max_damage left: None
right: Some(375)`, 8 passed/1 failed (`stats-red-test.log`) — and passes
after stamping (9 passed, `stats-green-test.log`). `gen_content.py
--check` is honestly extended: it now also asserts every committed
declaration carries the stamped components (`check_stamped_stats`), so it
proves tree-matches-jar **and** stamps-match-table **and** the Rust
census (`stats-unit-local.log`: `stamped stats match the documented table
for 72 items`).

**In game (parsed, fail-capable).** Default leg PASS + `EXIT:0`
(`stats-e2e-default.log`); SELFTEST inverts the steel pickaxe expectation
(1561 template vs documented 500) → FAIL + `EXIT:1`
(`stats-e2e-selftest.log`). Read-backs: inventory `max_damage` — steel
pickaxe **500** vs diamond pickaxe 1561, osmium pickaxe 1024 vs iron 250,
obsidian sword 4096, steel paxel 1000, wood paxel 118, steel shield 448
vs vanilla 336, lapis helmet 110 vs golden 77; `/attribute ... modifier
value get` — steel sword attack_damage **6.0**, diamond axe 8.0 vs osmium
axe **12.0**, glowstone pickaxe 3.0; worn totals — osmium helmet armor
**4.0**/toughness **3.0**, obsidian helmet knockback **0.2**, lapis
chestplate armor **4.0**; break ticks on stone — glowstone pickaxe **3**
(speed 15) vs diamond **11** (8), osmium **17** (4) vs iron **13** (6);
the 0.2.1 legs still pass (steel sword 6.888 vs stick 0.940, paxel rules,
24/24 equips, tags, unknown ids) and the lapis craft now reads
`durability_left: 128` (the documented 128, was the stone template's 131).
72/72 census and recipes green in the same run. No screenshot claim
(headless; nothing rendered is asserted).

Two pin quirks recorded, both worked around in the harness: (1) player
equipment attribute recollection lags one change at this pin — the first
`/attribute` answer after a held/worn swap reports the previous item's
modifier, so probes poll (the second answer is the stamped value, shown
in the log); (2) `minecraft:iron_sword` as a differential read the
previous probe's 6.0 even after settling, although `items.json` stamps
5.0 — the iron-sword differential was replaced by diamond axe (8.0).
Enchantability is proven by the declaration census (Rust test +
`gen_content --check`); the in-game inventory reply carries no separate
enchantable field (`components=none` — prototype-equal components are
elided), and `max_damage`/attributes above are the parsed in-game proofs.

### Changelog (0.2.2)

> **0.2.2 — documented per-material stats stamped as components.** Version /
> behaviour change: durability, mining speed, attack damage/speed, armour
> points, toughness, knockback resistance and enchantability on all 72 items
> are now the shipped jar's documented figures (upstream tag
> `v1.21.1-10.7.19.85` material defaults), stamped via declaration component
> patches (`max_damage`, `tool`, `attribute_modifiers`, `enchantable`,
> `repairable`) read back parsed in game (`max_damage` 500/1024/4096…,
> sword/axe modifier values 6.0/12.0, worn armour 4.0/3.0/0.2, break-tick
> speed differentials 15 vs 8 and 4 vs 6; SELFTEST `EXIT:1`). The harvest
> tier mapping, templates, models, tags and recipes are unchanged; a sword
> keeps its template cobweb rules, glowstone piglin neutrality stays
> blocked, and 55 recipes still need the parent ingots. Package: 401
> entries, **192,567 B**, sha256
> `63f1474e7cd947708c0ab68c8a33cc4080e1d751742e7144e454af40a54bddd4`,
> check/fits exit 0 at pin `11cd443`. Not published by this slice.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,verification-before-completion; BeautifulRust/rust-best-practices

## Recut to pin 11cd443 (0.2.1, 2026-12-11)

Old-port recut wave (owner ruling 2026-12-11): this port was frozen at retired
pin `0b14f8a` (every `sdk-0a875da…` asset answers HTTP 404, so 0.2.0 cannot be
rebuilt). Re-cut at the campaign pin **Horizon
`11cd4438f756aa5ed1fb90802dfde0cf7a9e38be` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`** via
`repin-port.sh mekanismtools --bump patch --apply` (dry-run saved first):
only the manifest `version` (0.2.0→0.2.1) and `[native] horizon` lines moved;
`Cargo.toml` version bumped in step. `src/runtime.rs` is byte-identical
(SHA-256 `e355bad90d31…`, verify-sdk-package confirms) and the 393 carried
assets/data files are unchanged — `tools/gen_content.py --check` stays green
("content tree matches the jar census", "Rust census: 72 item ids match the
jar"). No defect was found at the new pin, so no TDD fix was needed; the
additive API delta (0b14f8a→11cd443) forced no glue change (empty `Hooks`).

All evidence above from pins `1d63e0a`/`0b14f8a` is **historical**. The new
ladder (all through `build-slot.sh`, `CARGO_INCREMENTAL=0`, logs in
`ports/_shared/evidence/mekanismtools/recut-*.log`):

| Step | Result |
|---|---|
| fmt / tests / clippy / carry (`tools/unit.sh`) | fmt_exit=0, **8 passed**, clippy_exit=0 0 warnings, carry_exit=0 (`recut-unit.log`) |
| build ×2 | byte-identical, **176,049 B**, sha256 `8c7fe894f958ec72c67bfd300259d6b71e4954c6aec4242132bbf0bcd3a13ee2`, 0 packed Cargo.lock, 401 entries (`recut-build-slot.log`) |
| check | exit 0: `mekanismtools 0.2.1 (native-mod, format native-1/11cd443…/e59da909…, for 26.3)`, 176,049 B (`recut-check-fits.log`, `--json` ok:true) |
| fits | `--build 11cd443` → "11cd443 made for", exit 0 (`recut-fits.log`); `--build nightly`/`--horizon <sha>` exit 2 (no nightly SDK in channel) |
| launcher build | `native-11cd443-822e50491e8e built`, game at `~/.cache/horizon-e2e/11cd443/mekanismtools` (`recut-launcher-build.log`) |

Disclosure: one bare `cargo horizon-mod build` pair ran before the slot build
and was discarded; the recorded ×2 is the slot run (same sha).

### First in-game run at this pin — gap 9 closed

The 0.2.0 migration recorded "No in-game run at 0.2.0" (gap 9) because
`horizon-launcher` was not installed. It is now (shared launcher 0.2.92), and
`tools/e2e.sh` ran on the launcher-built 0.2.1 game with `CONTROL_GAME` = the
unmodified shared `11cd443` game:

- **control leg**: both sampled gives refused, inventory empty
  ("without the package: both gives were refused") — the ids come from this package.
- **census**: 72/72 items give-able (parsed per-id inventory counts), creative
  tab `mekanismtools:all` lists all 72 in generator order.
- **armour**: 24/24 pieces equip into their own slot and read back.
- **attack differential**: steel_sword 6.888 hp vs stick 0.940 hp (parsed before/after).
- **mining**: steel pickaxe breaks stone in 6 ticks, drops cobblestone, wears
  exactly 1; paxel breaks an oak log in 13 ticks while the pickaxe times out at
  16 (axe rule); paxel breaks dirt in 2 ticks (shovel rule).
- **tags**: pickaxe ∈ `#minecraft:pickaxes`, sword ∈ `#minecraft:swords`,
  helmet ∈ `#minecraft:head_armor`, pickaxe ∉ `#minecraft:swords`.
- **recipes**: 3 lapis + 2 sticks → 1 lapis pickaxe (ingredients consumed,
  output parsed from the crafting result), 5 lapis → 1 lapis helmet, with four
  empty controls (gapped, coal, wrong-rod, shifted) — `recipe PASS` in the log.
- **unknown ids refused**: `mekanismtools:not_a_tool`, `mekanismtools:steel_paxel_extra`.

Default leg `PASS` + `EXIT:0` (`recut-e2e-default.log`); `SELFTEST=1` leg
fails at the deliberately false equip assertion with `EXIT:1`
(`recut-e2e-selftest.log`) — the read-back is live. No screenshot claim (headless
run; data tier, no rendered output asserted).

Stale 0-byte logs from 2026-11 (`fmt.log`, `lock.log`, `sdk-fmt.log`) were
rename-preserved as `*.stale-empty-2026-11` (never hand-edited); see
`recut-stale-logs.txt`. Fresh fmt evidence: `recut-unit.log` fmt_exit=0.

### Changelog (0.2.1)

> **0.2.1 — recut to pin `11cd443`.** Version bump only in behaviour terms:
> same 72 items, same 393 carried files byte-for-byte, same byte-identical
> `runtime.rs` census (8 tests). What changed: the `[native]` pin moved from
> retired `0b14f8a` (assets 404, unbuildable) to `11cd4438…` so the package
> builds again, SDK `check`/`fits` pass at the new pin, and the package now has
> a proven in-game run at this pin (72/72 gives, control refuses, lapis recipes
> craft with ingredients consumed, SELFTEST exits 1). Package: 401 entries,
> **176,049 B**, sha256 `8c7fe894…3ee2`. Same limitations as 0.2.0: paxels
> creative/give only, template stats, vanilla shields, 55 of 65 recipes need
> the Mekanism parent ingots. Not published by this slice.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices

## Osmium cross-mod recipes — both packages in one game (evidence-only slice, 2026-12-11)

Gap 2's osmium half closed, **no package change** (evidence-only ruling
2026-11-21: the 0.2.2 bytes already shipped the recipes and stamps; this
slice proves them in a game carrying both delivered packages). Pin
**Horizon `11cd4438f756aa5ed1fb90802dfde0cf7a9e38be` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**. Delivered package unchanged:
**192,567 B, sha256
`63f1474e7cd947708c0ab68c8a33cc4080e1d751742e7144e454af40a54bddd4`**, 401
entries; `check`/`fits --build 11cd443` exit 0 (`osmium-check-fits.log`;
`--build nightly` exit 2, no nightly SDK in channel — recorded),
`verify-sdk-package` 1/1 exit 0. BUILD_LOCAL=1 scoped (as the stats slice):
local unit ladder, local check/fits, local launcher builds; the package
build step was not needed (no package change).

**Surface first (`tools/osmium_surface.py`, `osmium-surface.log`, exit 0).**
Both verdicts read from the delivered zips, not the sibling tree:

- parent `ports/mekanism/mekanism.hmod` as loaded: **298,107 B, sha256
  `eade8576d7cdc54d349ed2e2f1615a86311c3de962d22e8c66c2260f547e5d9b`**
  (0.2.21, 460 entries; manifest pin `11cd443…`): `mekanism:ingot_osmium`
  declaration present (`data/mekanism/horizon/item/ingot_osmium.json`,
  template `minecraft:gunpowder`) and `c:ingots/osmium` =
  `{"values":["mekanism:ingot_osmium"]}` — **PRESENT**.
- this port's 10 osmium shaped recipes present (4 armour, 5 tools,
  1 shield; `key.I = #c:ingots/osmium` throughout); the 11 osmium item
  declarations carry `minecraft:repairable: #c:ingots/osmium` and the
  pickaxe stamps `max_damage 1024` — **PRESENT**. No `blocked(parent-symbol)`.

**Games (all slot-leased, `CARGO_INCREMENTAL=0`).** Tools-only:
`launcher-game.sh build mekanismtools` → `native-11cd443-2fe6ceff5ccf`
(`osmium-launcher-build.log`). Both-packages: `tools/build-two-mod.sh`
(unzips the two **delivered** `.hmod` files into a bundle — the sibling
source tree is never read as build input — then `native-build`) →
`native-11cd443-4020549799bb`, "Compiling mekanism (1 of 2), Compiling
mekanismtools (2 of 2)", `left_out: []` (`osmium-two-mod-build.log`).
Parent-only: the parent slice's own existing export
(`~/.cache/horizon-e2e/11cd443/mekanism`, 0.2.21; its packaged manifest and
the ingot declaration/tag files are byte-identical to the delivered 0.2.21
zip — checked read-only); never built from this slice.

**In game (parsed, fail-capable; `e2e-osmium-default.log` PASS + `EXIT:0`;
`e2e-osmium-selftest.log` FAIL + `EXIT:1`).** On the tools-only main game
the 0.2.2 stats legs stay green (72/72 census, stamped `max_damage`/
attributes/armour/break-ticks, 24/24 equips, tags, lapis recipes, unknown
ids). Osmium legs (`tools/craft_osmium.py`):
- **tools-only phase** (live main game): `give mekanism:ingot_osmium` →
  count **0** after an attempted give of 3; sticks-only grid → result
  **null** ("osmium tools-only PASS").
- **both-packages leg**: 3× `mekanism:ingot_osmium` + 2 sticks →
  result slot `{"count":1,"durability_left":1024,"item":
  "mekanismtools:osmium_pickaxe","max_damage":1024,"slot":200}` (parsed);
  after taking it the grid is empty and inventory counts read
  ingots **0** / sticks **0** / pickaxe **1** (consumed). The gapped
  2-ingot control (cells 100,102 — contiguous 2 would be the osmium hoe
  pattern) stays **empty**. Cheap second family: 5 ingots →
  `osmium_helmet` ×1, ingots consumed to 0.
- **parent-only leg** (minimal Overworld launch, no arena): gives its own
  `mekanism:ingot_osmium` (count **1**), refuses
  `mekanismtools:osmium_pickaxe` (count **0**).
- **SELFTEST=1**: steel inversion skipped in osmium mode (echoed); the
  both-leg expects the iron template's 250 for the crafted osmium pickaxe
  → `reads 1024/1024, expected 250 (SELFTEST inversion)`, FAIL + `EXIT:1`.
  No screenshot claim (headless `--offscreen` run; nothing rendered is
  asserted). The 0.2.2 `repairable: #c:ingots/osmium` stamp now has a
  member in game (the tag the recipes matched against is the same tag the
  stamp names; repair-by-anvil use itself is not driven here).

**Harness fixes this slice (no product defect found).** (1) First both-leg
attempt crashed in the harness script: `held` was null because the crafting
menu was still open at `select` (and `ctl select` only reaches hotbar
slots while the crafted pickaxe sits in main-inventory slot 9) — the
assertion moved to the crafted stack's parsed result-slot fields.
(2) A tools-only relaunch and a parent-only End launch both flaked under
machine load ("not ready after 300 seconds" / `dimension: null`): the
tools-only phase now runs on the live main game and the parent-only leg
uses a minimal launch. Attempts preserved as
`osmium-e2e-default-attempt1..5-*.log`; the first invocation also failed
once on a relative `tools/e2e.sh` path (absolute path required). One slot
wrapper run hit a concurrent editor's mid-edit syntax error in
`build-slot.sh` itself; re-run was clean (unit green either way).

**Concurrency disclosure.** While this slice ran, the sibling session
re-cut the parent package: `ports/mekanism/mekanism.hmod` is now **0.2.22,
308,185 B, sha256
`bc2cb07f55e1d88f4dda6a5abcb7d181105746d6b1b4ddaa9a23823dafbc9c73`** —
byte check read-only: its `ingot_osmium` declaration and `c:ingots/osmium`
tag entries are byte-identical to the 0.2.21 bytes loaded above, so the
proof stands for the current delivered parent too; the games above were
built from the 0.2.21 bytes stated. No bump:
no recipe/stamp defect was measured, so per the evidence-only ruling this
slice is **not a new version**; the orchestrator appends nothing for it
beyond noting the proof on PR #1978 if desired.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/none (no Rust change)

## Gap 2 remaining metals — surface re-check (evidence-only slice, 2026-12-11)

Surface-first re-check of the parent's **current delivered** package for
the four remaining Gap-2 metals. Pin **Horizon
`11cd4438f756aa5ed1fb90802dfde0cf7a9e38be` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**. BUILD_LOCAL=1 scoped (as the
osmium slice states it): local unit ladder, local check/fits, local
launcher build and local e2e (`--offscreen` keeps the e2e local). No
package build: **no package change, no bump** (evidence-only ruling).
`ports/mekanism/**` read-only throughout (delivered zip loaded only;
never edited or built); no publishing/PRs.

**Parent as loaded at slice start:** `ports/mekanism/mekanism.hmod`
**308,185 B, sha256
`bc2cb07f55e1d88f4dda6a5abcb7d181105746d6b1b4ddaa9a23823dafbc9c73`**
(**0.2.22**, 468 entries, manifest pin `11cd443…`). This port:
**192,567 B, sha256
`63f1474e7cd947708c0ab68c8a33cc4080e1d751742e7144e454af40a54bddd4`**
(0.2.2, 401 entries).

**Census (`tools/gap2metals_surface.py`, `gap2metals-surface.log`,
exit 0)** — per metal: parent ingot declaration, `c:ingots/<metal>`
tag, this port's pickaxe recipe, pickaxe `max_damage` stamp:

| Metal | Parent ingot decl | `c:ingots/<metal>` tag | Tools pickaxe recipe | Pickaxe `max_damage` | Verdict |
|---|---|---|---|---:|---|
| steel | ABSENT (no `ingot_steel`) | ABSENT (no tag file) | PRESENT (`III/ R / R `, `I=#c:ingots/steel`) | 500 | `blocked(parent-symbol: mekanism:ingot_steel)` |
| bronze | ABSENT | ABSENT | PRESENT (`I=#c:ingots/bronze`) | 375 | `blocked(parent-symbol: mekanism:ingot_bronze)` |
| refined_glowstone | ABSENT | ABSENT | PRESENT (`I=#c:ingots/refined_glowstone`) | 384 | `blocked(parent-symbol: mekanism:ingot_refined_glowstone)` |
| refined_obsidian | ABSENT | ABSENT | PRESENT (`I=#c:ingots/refined_obsidian`) | 4096 | `blocked(parent-symbol: mekanism:ingot_refined_obsidian)` |

All four metals: 10 tools recipes each present in the delivered zip, and
every pickaxe declaration stamps the documented `max_damage` and
`repairable: #c:ingots/<metal>` — the tools half is complete; only the
parent ingots (and their tag membership) are missing, exactly as the
osmium slice measured for 0.2.21. No metal is present, so no
both-packages craft was attempted (the ingot ids do not exist to give).
**No defect measured in this port; no bump.**

**Legs green (slot-leased, `CARGO_INCREMENTAL=0`; logs
`gap2metals-*.log`, copies in `repin-11cd443/`):** unit fmt_exit=0,
**9 passed**, clippy_exit=0 (0 warnings), carry_exit=0 (stamped-stats +
jar-census checks) (`gap2metals-unit-local.log`, exit 0); check exit 0
(`mekanismtools 0.2.2`, 192567 B), fits `--build 11cd443` exit 0
("11cd443 made for"), fits `--build nightly` exit 2 (no nightly SDK in
channel — recorded)
(`gap2metals-check-fits.log`); launcher build
`native-11cd443-2fe6ceff5ccf` exit 0 (`gap2metals-launcher-build.log`);
tools-only e2e **PASS + `EXIT:0`** (`gap2metals-e2e-default.log` — the
0.2.2 stats legs: 72/72 census, stamped `max_damage`/attributes/armour/
break ticks, 24/24 equips, attack/mining/tags/lapis/unknown; osmium
both-packages legs not re-run, they were proved on the parent 0.2.21
bytes whose osmium entries are byte-identical in 0.2.22, see the osmium
section's concurrency disclosure); SELFTEST inverts the steel pickaxe
expectation (1561 template vs documented 500) → `max_damage reads '500',
documented 1561`, **FAIL + `EXIT:1`** (`gap2metals-e2e-selftest.log`);
`verify-sdk-package` 1/1 exit 0 (`gap2metals-verify-sdk.log`). No
screenshot claim (headless `--offscreen` runs; nothing rendered is
asserted).

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (no Rust change)

## Paxel crafting carried (0.2.3, 2026-12-11)

Gap 3 closed. All 11 `mekanismtools:paxel` recipes are carried as
`minecraft:crafting_shaped` recipes from the material's own axe +
pickaxe + shovel, plus 2 sticks (`#c:rods/wooden`) — 2 iron ingots
(`#c:ingots/iron`) for steel — and proven crafted in game. Pin
**Horizon `11cd4438f756aa5ed1fb90802dfde0cf7a9e38be` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**. BUILD_LOCAL=1 scoped:
local unit ladder, local check/fits, local launcher build, local e2e
(`--offscreen`). No publishing by this slice (orchestrator appends to
PR #1978); sibling `ports/mekanism/**` read-only.

**Jar audit (`tools/paxel_surface.py` → `paxel-surface.log`, exit 0).**
Jar `MekanismTools-1.21.1-10.7.19.85.jar` (526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc`) ships 11
`mekanismtools:paxel` recipes, all pattern `["APS"," R "," R "]`
(A = the material's axe, P = pickaxe, S = shovel — the tools' own
items, not materials), the 12th paxel recipe (`netherite_paxel`) being
a vanilla `minecraft:smithing_transform` already carried in 0.2.2.
Per-recipe verdicts (pattern/key/result abbreviations, full text in
the surface log): bronze, lapis_lazuli, osmium, refined_glowstone,
refined_obsidian (modded tools, R=`#c:rods/wooden`), wood, stone,
iron, gold, diamond (vanilla tools, R=`#c:rods/wooden`) and steel
(modded tools, R=`#c:ingots/iron`) — every one
`shaped-translation PRESENT` (plain item ingredients match by id at
the pin, no component predicate needed; upstream `PaxelRecipe`
extends a shaped recipe, so pattern/key/result translate 1:1) plus
the shared residue `blocked(paxel-assemble-durability-scaling)`.

**Two carry fixes this slice.** (1) The steel recipe's R tag
`#c:ingots/iron` had no member in the port tree, so the recipe could
never match; the hand-written convention tag
`data/c/tags/item/ingots/iron.json` (`["minecraft:iron_ingot"]`, the
same pattern as the existing rods/gems tags) now ships. (2) Upstream
`PaxelRecipe.assemble()` scales the result's damage by the component
tools' remaining durability (and refuses a result that rounds to 0
durability); a static shaped result is always fresh, so recombining
damaged tools is the recorded deviation — fresh-tool crafting, the
survival path, is identical. Enchantments on component tools are
discarded upstream too, so that half matches.

**TDD.** New census test
`the_eleven_paxel_recipes_are_shaped_from_their_three_tools` failed
first on the 0.2.2 tree (`bronze/tools/paxel.json: No such file or
directory`, 0 passed/1 failed, `paxel-red-test.log`) and passes after
the carry (10 tests: 9 prior + 1 paxel, `paxel-unit-local.log`
fmt/test/clippy/carry all exit 0; `gen_content.py --check` asserts
the stamped stats, the jar census and the 72-item Rust census).
Recipes carried by the generator (`tools/gen_content.py`), not by
hand: 11 new files under `data/mekanismtools/recipe/` (per-material
`tools/paxel.json` for the six modded materials, `<tier>_paxel.json`
for the five vanilla ones) plus the iron-ingot tag; the delivered
65 → 76 recipes.

**In game (parsed, fail-capable; `paxel-e2e-default.log` PASS +
`EXIT:0`; `paxel-e2e-selftest.log` FAIL + `EXIT:1`).** All 11 paxels
crafted through the crafting table (`tools/craft_paxel.py`), every
case asserting the parsed result slot (id, count 1,
`max_damage`/`durability_left` = 2× the material's documented uses),
an empty grid after taking the result, and inventory counts 0 for
every input: steel 1000 (result slot
`{"count":1,"durability_left":1000,"item":"mekanismtools:steel_paxel","max_damage":1000,"slot":200}`),
bronze 750, lapis 256, osmium 2048, refined_glowstone 768,
refined_obsidian 8192, wood 118, stone 262, iron 500, gold 64,
diamond 3122. Wrong-combo differentials stay empty: mixed materials
(steel axe/pickaxe + osmium shovel + 2 iron) → result `null`; wrong
rod (three steel tools + 2 sticks) → `null`. The stats legs stay
green in the same run (72/72 census, control game refuses the ids,
stamped-component read-backs, 24/24 equips, attack/mining/tags/lapis
recipes, unknown ids). SELFTEST=1 inverts the steel pickaxe
expectation (1561 template vs documented 500) and fails at the stats
phase with `FAIL` + `EXIT:1` before the paxel leg, per the harness's
documented ordering — the `craft_paxel.py` steel inversion
(1000 → 1561) is the counterfactual in osmium-mode ordering and was
not reached in this plain run; the parsed 1000 read-back's liveness
is the stats inversion on the same component mechanism. No
screenshot claim (headless `--offscreen` run; nothing rendered is
asserted).

**Osmium legs not re-run in this run (disclosed).** This was a plain
tools-only run (`OSMIUM_BOTH_GAME` unset). The paxel slice changes no
osmium recipe or declaration (generator census and `--check` green;
`verify-sdk-package` confirms the package matches the tree), so the
osmium both-packages proof on the 0.2.2 bytes stands; the existing
two-mod export predates 0.2.3. The parent zip also changed
concurrently during this slice (read-only check at slice end:
543 entries; still no `ingot_steel`/`ingot_bronze`/
`ingot_refined_glowstone`/`ingot_refined_obsidian` declarations or
`c:ingots/<metal>` tags — Gap 2 stays
`blocked(parent-symbol: mekanism:ingot_<metal>)`).

**Ladder (slot-leased, `CARGO_INCREMENTAL=0`; logs
`ports/_shared/evidence/mekanismtools/paxel-*.log`, copies in
`repin-11cd443/`):** unit fmt_exit=0, **10 passed**, clippy_exit=0
(0 warnings), carry_exit=0 (`paxel-unit-local.log`); package built
twice byte-identical (`paxel-build1.log`, `paxel-build2.log`);
check exit 0 (`mekanismtools 0.2.3`, 197,852 B), fits
`--build 11cd443` exit 0 ("11cd443 made for"), fits
`--build nightly` exit 2 (no nightly SDK in channel — recorded)
(`paxel-check-fits.log`); `verify-sdk-package` 1/1 exit 0
(`paxel-verify-sdk.log`: package matches the tree, runtime
byte-identical tree↔package `ea1af0cbc7b1`, 413 entries, no packed
`Cargo.lock`); launcher build `native-11cd443-f7e8409d230b` exit 0
(`paxel-launcher-build.log`). Package: **197,852 B, sha256
`d7ddd2b13385fe89298bce9bb314f6a7916ea094b3ed3540907226026aef6be3`**,
413 entries.

### Changelog (0.2.3)

> **0.2.3 — paxel crafting carried.** The eleven `mekanismtools:paxel`
> recipes are now shaped recipes from the material's own axe +
> pickaxe + shovel plus two sticks (two iron ingots for steel, whose
> hand-written `c:ingots/iron` convention tag now ships so the recipe
> can match), each proven crafted in game with parsed output and
> consumed inputs (steel paxel `max_damage` 1000; mixed-materials and
> wrong-rod controls empty; SELFTEST `EXIT:1`). One deviation:
> upstream scales a crafted paxel's damage by its component tools'
> remaining durability — a static shaped result is always fresh, so
> recombining damaged tools is not proportional
> (`blocked(paxel-assemble-durability-scaling)`). Everything else is
> unchanged from 0.2.2 (72 items, stamped stats, 65 prior recipes;
> 45 of them plus the steel/bronze/glowstone/obsidian tool recipes
> still need the parent ingots, Gap 2). Package: 413 entries,
> **197,852 B**, sha256
> `d7ddd2b13385fe89298bce9bb314f6a7916ea094b3ed3540907226026aef6be3`,
> check/fits exit 0 at pin `11cd443`. Not published by this slice.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review,rust-port

## Banner-shield crafting carried (0.2.4, 2026-12-12)

The jar's one remaining custom recipe is carried. Pin **Horizon
`11cd4438f756aa5ed1fb90802dfde0cf7a9e38be` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**. BUILD_LOCAL=1 scoped: local
unit ladder, local package builds (`cargo horizon-mod build`), local
check/fits, local launcher build, local e2e (`--offscreen`). No publishing
by this slice (orchestrator appends 0.2.4 to PR #1978); sibling
`ports/mekanism/**` read-only (delivered zip loaded only, for the Gap-2
census).

**Jar audit (`tools/bannershield_surface.py` →
`bannershield-surface.log`, exit 0).** The jar recipe
`data/mekanismtools/recipe/banner_shield.json` is only
`{"type":"mekanismtools:banner_shield","category":"misc"}`: the serializer
is a `SimpleCraftingRecipeSerializer` over `MekBannerShieldRecipe`
(upstream tag `v1.21.1-10.7.19.85`, commit
`a00109e4856fd38b9c5b3dd7f22ce4a59cd65a80`, read for behaviour only;
`ToolsRecipeSerializers.java:20`, datagen at `ToolsRecipeProvider.java:110`).
That class is a `CustomRecipe` (`MekBannerShieldRecipe.java:17`): `matches`
(`:24-48`) requires exactly one `BannerItem` and one `ItemMekanismShield`
stack and nothing else, and refuses a shield whose
`minecraft:banner_patterns` layers are non-empty; `canCraftInDimensions`
is `width * height >= 2` (`:74-76`); `assemble` (`:52-71`) copies the
shield stack and sets `minecraft:banner_patterns` from the banner and
`minecraft:base_color` from the banner item's colour. The six
`ItemMekanismShield` instances are exactly the six material shields.

**Pin surface verdict.** A shaped translation would be unfaithful (its
static result cannot copy an arbitrary banner's pattern layers/base
colour), but the pin's `minecraft:crafting_special_shielddecoration` is
the same rule field for field: it parses `banner`/`target`/`result`
(`crates/horizon-client/src/crafting.rs:1884-1892`), matches exactly two
stacks — one banner (with a banner colour) and one target with empty
pattern layers (`:747-770`) — and assembles onto `result.over(shield, 0)`
with the banner's layers and base colour (`:1019-1041`), preserving the
input shield's damage/components as upstream's `copy()` does. Because a
vanilla-shaped result names one shield id (`Template.over`, `:159`), the
one jar recipe is carried as **six recipes**, one per material shield,
each mirroring vanilla 26.3's own `shield_decoration.json`
(`banner: "#minecraft:banners"`, `target`/`result` the material shield):
`data/mekanismtools/recipe/banner_shield_<material>.json`, generator-written
with `"category": "misc"` kept from the jar. Delivered recipes 76 → 82.

**TDD.** New census test
`the_banner_shield_recipes_decorate_each_material_shield` failed first on
the 0.2.3 tree (`banner_shield_bronze.json: No such file or directory`,
10 passed/1 failed, slot exit 101, `bannershield-red-test.log`) and passes
after the carry (11 tests: 10 prior + 1 banner-shield,
`bannershield-unit-local.log`: fmt_exit=0, clippy_exit=0 with 0 warnings,
carry_exit=0 — stamped stats, jar census, 72-item Rust census, and
`gen_content.py --check` tree-match).

**In game (parsed, fail-capable; `bannershield-e2e-default.log` PASS +
`EXIT:0`).** All six shields decorated through the crafting table
(`tools/craft_banner.py`): the banner is given with an explicit
`minecraft:banner_patterns` layer (distinct pattern/colour per material,
so a static result could not pass), every case asserting the parsed
result slot (id, count 1, documented shield `max_damage`/`durability_left`:
steel 448, bronze 403, lapis_lazuli 224, osmium 672, refined_glowstone 381,
refined_obsidian 1680), the result stack's `components` SNBT carrying that
banner's pattern layer and base colour verbatim (e.g. steel:
`{"minecraft:banner_patterns":[{color:"white",pattern:"minecraft:cross"}],"minecraft:base_color":"red"}`),
an empty grid after taking the result, and the banner consumed (inventory
count 0). Differentials stay empty: an already-decorated steel shield +
patterned banner → `null`; shield + stick → `null`; shield + banner +
dirt (three stacks) → `null`; shield alone → `null`. The banner leg runs
before the stats phase in `tools/e2e.sh`, so `SELFTEST=1` genuinely
inverts here: expecting `minecraft:skull` on the steel shield →
`FAIL ... components do not carry the pattern layer 'minecraft:skull'`
against the given cross layer, **FAIL + `EXIT:1`**
(`bannershield-e2e-selftest.log`). The stats/paxel/lapis legs stay green
in the same default run (72/72 census, control game refuses the ids,
stamped-component read-backs, 24/24 equips, attack/mining/tags, all eleven
paxels). No screenshot claim (headless `--offscreen` run; nothing rendered
is asserted). One harness attempt failed on a multi-component give SNBT
for the already-decorated control (`Invalid ID` at the second component);
the control now gives non-empty `banner_patterns` only — the decorated
state both recipes refuse — preserved as
`bannershield-e2e-default-attempt1.log`.

**Gap 2 re-check (rides along).** Parent delivered bytes **did** change
since the paxel slice: `ports/mekanism/mekanism.hmod` is now **0.2.23,
337,695 B, sha256
`5628908ae3aca756e21641983420831b855ed860f9dd9e42cb2d81967dfc07a8`** (543
entries; was 0.2.22/`bc2cb07f…` at the gap2metals slice). Census
(`tools/gap2metals_surface.py` + the census section of
`bannershield-surface.log`): still no `ingot_steel`, `ingot_bronze`,
`ingot_refined_glowstone` or `ingot_refined_obsidian` declaration and no
`c:ingots/<metal>` tag — all four stay
`blocked(parent-symbol: mekanism:ingot_<metal>)`, and their pickaxe recipes
remain present-but-uncraftable. No Gap-2 metal landed, so no both-packages
craft leg was attempted (per the brief's condition); the osmium
both-packages proof stands on its recorded bytes.

**Ladder (slot-leased, `CARGO_INCREMENTAL=0`; logs
`ports/_shared/evidence/mekanismtools/bannershield-*.log`, copies in
`repin-11cd443/`):** unit fmt_exit=0, **11 passed**, clippy_exit=0
(0 warnings), carry_exit=0 (`bannershield-unit-local.log`); package built
twice byte-identical (`bannershield-build1.log`, `bannershield-build2.log`):
**200,160 B, sha256
`ff99b1320a7c3eb55e0786f72e91c9695bb83a9bd9695857adf0c6b93890e813`**,
419 entries, no packed `Cargo.lock`; check exit 0 (`mekanismtools 0.2.4`,
200160 B), fits `--build 11cd443` exit 0 ("11cd443 made for"), fits
`--build nightly` exit 2 (no nightly SDK in channel — recorded)
(`bannershield-check-fits.log`); `verify-sdk-package` 1/1 exit 0
(`bannershield-verify-sdk.log`: package matches the tree, runtime
byte-identical tree↔package `b3a159fd26cc`, 419 entries); launcher build
`native-11cd443-d62557e1466e` exit 0 (`bannershield-launcher-build.log`).

### Changelog (0.2.4)

> **0.2.4 — banner-shield crafting carried.** The jar's one
> `mekanismtools:banner_shield` custom recipe (one banner + one bare
> material shield) is now six `crafting_special_shielddecoration` recipes,
> one per material shield, mirroring vanilla's shield-decoration rule:
> the banner is consumed and its pattern layers and base colour are
> copied onto the shield (each of the six proven crafted in game with a
> distinct given pattern, parsed result components, and empty
> already-decorated/stick/three-stack/shield-alone controls; SELFTEST
> `EXIT:1`). The shields' custom plate renderer and blocking model still
> need the client half, and 45 recipes still need the parent ingots
> (Gap 2; parent 0.2.23 census unchanged for the four metals). Package:
> 419 entries, **200,160 B**, sha256
> `ff99b1320a7c3eb55e0786f72e91c9695bb83a9bd9695857adf0c6b93890e813`,
> check/fits exit 0 at pin `11cd443`. Not published by this slice.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review,rust-port

## Armour trims carried (0.2.5, 2026-12-15)

Gap 5 (armour trims) closed; Gap 2 re-checked and still blocked at the
current parent delivery (below). Recut to the campaign pin inside this
slice: the manifest named retired `11cd443…`, and
`ports/tools/launcher-game.sh` refuses a non-`7ec3f5b` package
(`pins horizon …, the launcher's Nightly is 7ec3f5b…`), while the parent
delivered zip is `7ec3f5b`-only — so no in-game proof at the campaign pin
was possible at the old pin. Pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates re-run at gate: both exit 0 (MIT rank 0; ours on
main, Update route). Version 0.2.5 verified unused against registry main
(`mods/mekanismtools.toml` on `main` lists only 0.2.0). Queue at gate:
4/5 slots running, 0 waiting; every compile step forwarded first
(`BUILD_LOCAL` unset), bare `cargo` via PATH.

**Gate (verbatim Next slice quoted in
`ports/_shared/evidence/mekanismtools-nextslice/gate.log`).** Part A,
Gap 2: the parent's current delivered zip is **0.2.41, 406,434 B, sha256
`8b8df36294e08d3efab276ddf626224e5d5129b20b9c7a1ccafe4101ea93239e`**,
615 entries, pin `7ec3f5b…` (was 0.2.23 at the bannershield slice). Census
(`tools/gap2metals_surface.py` exit 0, `gap2metals-surface-rerun.log`):
still no `ingot_steel`/`ingot_bronze`/`ingot_refined_glowstone`/
`ingot_refined_obsidian` declaration and no `c:ingots/<metal>` tag — all
four stay `blocked(parent-symbol: mekanism:ingot_<metal>)`; no two-mod
craft leg was attempted (the ids do not exist to give). Part B, trims:
IMPLEMENT (below).

**Jar audit (`tools/trim_surface.py` → `trim-surface-rerun.log`, exit 0).**
The jar ships **240 `*_trim` models** (24 pieces × 10 trim materials:
quartz, iron, netherite, redstone, copper, gold, emerald, diamond, lapis,
amethyst — the jar's `minecraft:trim_type` override order 0.1…1.0 on every
piece model), each `parent minecraft:item/generated` with
`layer0 = mekanismtools:item/<material>/<slot>` and
`layer1 = minecraft:trims/items/<slot>_trim_<material>` (the vanilla
palette sprite; the jar ships no `*_trim.png`). Trim *recipes* are
vanilla-generic (`minecraft:smithing_trim` over `#minecraft:trimmable_armor`
+ `#minecraft:trim_materials`, 18 patterns in 26.3); our 24 pieces enter
`trimmable_armor` through the jar-carried head/chest/leg/foot_armor tags,
so this slice carries only the visual half, exactly as vanilla 26.3 does:
one **`minecraft:select` item definition per armour piece** on
`minecraft:trim_material` (jar-order cases → the 240 trim models,
fallback = the plain model), generated by `tools/gen_content.py`
(`TRIM_MATERIALS`, census `trim_models: 240`). 26.3 adds a resin trim
material vanilla-side, but the 1.21.1 jar predates it and ships no resin
trim model, so the carried set is the jar's ten; a resin trim falls back
to the plain model (recorded deviation, no fabricated model).

**TDD.** The census test
`armour_pieces_carry_trim_select_definitions_and_models` (written by the
earlier trim-surface attempt) failed first on the 0.2.4 tree, forwarded:
`bronze_helmet: missing "type":"minecraft:select"`, 11 passed/1 failed
(`armourtrim-red-sdk-test.log`). After the generator carry: **12 passed**,
clippy 0 warnings, fmt clean, `gen_content.py --check` exit 0 (tree
matches jar census + stamped stats + 72-item Rust census; the carry leg
fails *forwarded* on the remote resources path — fresh logged failure —
so it runs scoped-local, exit 0).

**In game (parsed, fail-capable) — Tier G hosted acceptance leg.**
Author repo `AdLf0208/mekanism_tools` (registry `source` field), branch
`test/github-actions-mekanismtools` @ `d443c5d` carrying the exact slice
bytes (source + harness + adapted template workflow, `RUN_SELFTEST=true`,
`BUILD_PACKAGE_IF_MISSING=true` because `tools/e2e.sh` hard-requires a
root `<mod>.hmod`); run **49517554592, Success, 14m04s** (ladder 3m20s,
e2e 13m59s; logs mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49517554592/`,
copies `e2e-armourtrim-{default,selftest}.log` in
`ports/_shared/evidence/mekanismtools/`). Launcher form: **released
0.2.110 direct** — `native-7ec3f5b-316443d26f31 built and selected`,
`EXIT:0`, no pin-built fallback leg. Parsed evidence: six smithing cases
craft with the result's `minecraft:trim` component verbatim (e.g. steel
helmet `material:"minecraft:gold",pattern:"minecraft:coast"`,
`durability_left 220`), template+addition consumed (counts 0), controls
empty (`wrong addition … -> null`, `non-armour base … -> null`, plus
wrong-template and missing-template), `armour trim PASS: … all 240
carried trim combos give-accepted and read back parsed` (batches
36/36…240/240); default leg `PASS: 72/72 items … armour trims apply …`
+ `EXIT:0`; `SELFTEST=1` fails at the trim inversion
(`result components do not carry the trim material
'material:"minecraft:iron"'` against the given gold) + `EXIT:1`. The
hosted PASS is this slice's e2e acceptance leg (policy flipped
2026-12-15); no local leased leg was run. **No screenshot claim:** the
leg is headless/offscreen-parsed only — nothing rendered is asserted;
the trim *definitions/models* are proven by the Rust census test and the
smithing component read-backs above, not by a frame.

**Ladder (slot-leased, `CARGO_INCREMENTAL=0`, forwarded first):**
unit/clippy/fmt/build×2/check/fits all PASS remote (pipeline
`20261215-115306`); check exit 0 (`mekanismtools 0.2.5`, native-1/
`7ec3f5b46c…`/`e59da909…`, 285,990 B), fits `--build 7ec3f5b` exit 0
("7ec3f5b made for"), fits `--build nightly` exit 2 (no nightly SDK in
channel — recorded) (`armourtrim-check-fits.log`);
`verify-sdk-package.py` 1/1 exit 0. Package: **285,990 B, sha256
`d25f3430e8ef2973da472a2935a8e65a49bc3be690e51d13a0904782d2b28555`**,
659 entries (419 + 240 trim models), no packed `Cargo.lock`.

### Changelog (0.2.5)

> **0.2.5 — armour trims carried; recut to pin `7ec3f5b`.** Each of the 24
> armour pieces now carries one `minecraft:select` item definition on
> `minecraft:trim_material` over the jar's 240 trim models (10 materials in
> the jar's override order, fallback the plain model), so a trim applied at
> a smithing table shows on the piece; trims craft through vanilla's
> generic smithing_trim recipes (parsed `minecraft:trim` pattern+material,
> template and addition consumed, wrong-template/stick/sword/missing-
> template controls empty, all 240 combos read back; SELFTEST `EXIT:1`).
> The manifest pin moves from retired `11cd443` to
> `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` (launcher 0.2.110), gate-proven
> incompatible at the old pin. Gap 2 re-checked against parent 0.2.41:
> still no steel/bronze/refined_glowstone/refined_obsidian ingots
> (`blocked(parent-symbol: mekanism:ingot_<metal>)` ×4). Package: 659
> entries, **285,990 B**, sha256
> `d25f3430e8ef2973da472a2935a8e65a49bc3be690e51d13a0904782d2b28555`,
> check/fits exit 0 at pin `7ec3f5b`. Not published by this slice.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,verification-before-completion; BeautifulRust/rust-best-practices

## Shield client-half audit (evidence-only slice, 2026-12-15)

**No package change, no bump** (0.2.5 bytes stand, now published #2304):
the surface audit below lands two precise `blocked(<symbol>)` verdicts
and one harness proof leg. Pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates at gate: both exit 0. Full gate log:
`ports/_shared/evidence/mekanismtools-shieldaudit/gate.log`.

**Gap 2 re-checked first** (`tools/gap2metals_surface.py` exit 0): the
parent's delivered zip is unchanged — **0.2.41, 406,434 B, sha256
`8b8df362…93239e`**, 615 entries. Steel/bronze/refined_glowstone/
refined_obsidian ingot declarations and `c:ingots/<metal>` tags all
still ABSENT → `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4.

**Shield surface verdicts (per part, with cites).**
- *Blocking variant switch* — **live, already shipped equivalently.**
  The jar's `<mat>_shield.json` switches on the custom predicate
  `mekanismtools:blocking` (upstream `ToolsClientRegistration.java:35-38`
  at tag `v1.21.1-10.7.19.85`: `entity.isUsingItem() &&
  entity.getUseItem() == stack`); vanilla 26.3's own shield definition
  switches on `minecraft:using_item`, which the pin evaluates as
  exactly that predicate (`owner.using_this_item`,
  `crates/horizon-assets/src/item_model.rs` condition eval), and
  `gen_content.py` has shipped that definition for all six shields
  since slice 1. A custom-property clone is expressible
  (`Hooks::item_model_property`, precedent `ports/powah`) but changes
  nothing observable, and the jar bases differ only by particle
  textures `mekanism:block/block_<mat>` that the parent port does not
  register — swapping bases would regress tools-only. Not landed.
- *Raised-shield pose* —
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`:
  proven in game (below), a raised mek shield takes the sword BLOCK
  pose (turned across the body) because the pin's first-person pose
  chooses the shield pose by item-id equality only
  (`game/interface/frame_geometry.rs:424-426`,
  `game/items/item_use.rs:636-644`). `Hooks::use_animation` can change
  the animation enum but cannot set that flag.
- *Plate texture* —
  `blocked(no shield plate texture route: SpecialKind::Shield has no texture field and registered-special parts name pack item models only; shield geometry is entity-layer minecraft:shield#main, not a pack item model)`:
  upstream draws the vanilla `ShieldModel` layer with per-material
  `entity/shield/<mat>` textures (`RenderMekanismShieldItem.java`,
  `ShieldTextures.java` at the tag); the pin's builtin shield special
  hardcodes `entity/shield/shield_base[_nopattern]`
  (`crates/horizon-assets/src/item_model/special.rs:195`,
  `crates/horizon-client/src/item_render/special.rs:618-635`), and a
  registered special renderer's parts name pack item models, while
  the shield geometry exists only as the baked entity layer
  `minecraft:shield#main` in prepared `entity-models.json`.

**In game (parsed + vision, fail-capable).** New harness leg
`tools/craft_shield.py` (runs first in `tools/e2e.sh`): give + select
steel shield and the vanilla-shield differential, hold right mouse,
screenshot lowered/raised/released in the same run. Local default leg
PASS + `EXIT:0` (`e2e-local-direct4.log`): steel raised-vs-lowered
region diff **107,974 px**, released diff **288 px**; vanilla
**113,239 / 0 px**; held item parsed exact (`mekanismtools:steel_shield`,
`max_damage 448`) in both poses; trim leg 240/240 and the full 72-item
scenario green in the same run. **Vision (read-opened frames,
`evidence/mekanismtools-shieldaudit/shots/`):** steel lowered shows
the shield held low at the right edge; steel raised shows the item
turned away across the body with **no shield plate raised** — agreeing
with the parsed diff and with the pose root cause above (the switch
fires; the pose is the sword BLOCK pose). The vanilla raised frame
shows the big oak plate centre-right. `SELFTEST=1` inverts the steel
expectation → `FAIL: steel: SELFTEST expecting raised==lowered but
observed 108034 differing pixels`, `EXIT:1`
(`e2e-local-selftest.log`, first failure, before the trim leg).
GH leg (same frozen harness bytes, run 49534598108 via
`gh-slice.sh` prepare/dispatch, branch `ffa87b8`): **Success** —
released 0.2.110 direct (`native-7ec3f5b-316443d26f31 built`,
`EXIT:0`), ladder 12 passed/clippy/fmt `EXIT:0`, default
`PASS: 72/72 items … the steel shield blocking switch raises and
releases …` + `EXIT:0`, SELFTEST `FAIL: steel: SELFTEST expecting
raised==lowered but observed 108223 differing pixels` + `EXIT:1`;
logs mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49534598108/`.
The local slot tooling was removed mid-slice (GH-primary ruling;
`build-slot.sh` exits 77), so the local vision leg ran directly on
the already-built 7ec3f5b export with released launcher 0.2.110
(same native hash as the hosted build).

**Unchanged proof.** Package byte-identical to 0.2.5 (sha256
`d25f3430…8555`, 659 entries); 12 census tests + 240 trim census
intact (no Rust/content change). Fresh gates: `verify-sdk-package`
1/1 exit 0, `check-slice --strict` ok, `check-e2e-logs --strict`
18 logs ok. Artefacts pruned after both legs recorded (hosted run
completed, idle-checked): local export
`~/.cache/horizon-e2e/7ec3f5b/mekanismtools` (276M), GH scratch clone
`/tmp/opencode/mekanismtools-gh2` (3,7M), empty `ports/mekanismtools/target`.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Advancements + translations carried (0.2.6, 2026-12-15)

Gap 6 closed. Pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**
(released, hosted). Licence/dispatch gates at gate: both exit 0.
Version 0.2.6 verified unused against registry main (GitLab API:
`mods/mekanismtools.toml` on main lists only 0.2.0). Full gate log:
`ports/_shared/evidence/mekanismtools-advancements/gate.log`.

**Re-gates (short, unchanged).** Gap 2: parent zip unchanged at
0.2.41 (406,434 B, `8b8df362…93239e`) — all four metals still
`blocked(parent-symbol: mekanism:ingot_<metal>)`. Shield pose:
`frame_geometry.rs:426` still `stack.item == "minecraft:shield"` —
`blocked(held_use_pose shield flag …)` unchanged. Shield plate:
`SpecialKind::Shield` still texture-less — blocked unchanged. No
re-proof legs run for these.

**Jar inventory vs carried (before).** 6 advancements, each one
`minecraft:inventory_changed` criterion over an any-of item list
(alternate_armor 24 pieces, alternate_tools 30, not_enough_shielding
6, better_than_netherite 4 obsidian, loved_by_piglins 4 glowstone,
paxel 12), no rewards; 3 parented under `mekanism:materials`/`root`
(parent port carries no advancements — verified in its zip), 2 under
`alternate_armor`, 1 (`paxel`) under `mekanism:root`. Lang: 80 files,
8,969 keys (en/fr/ja/zh complete at 800; most others partial at
184–185), of which only `en_us` was carried.

**Pin surfaces.** Advancement files parse as-is (loader accepts the
jar's `{count:1,id}` icons and any-of items lists; precedent ports
carry the same shape) and `inventory_changed` criteria are indexed
and evaluated per inventory tick. Missing parents do not block
parsing or granting — only tree placement (`Tree.children()` leaves
orphans uninserted). There is **no** `execute if advancement`
condition (26.3 execute conditions have none), so grant state is read
parsed through the revoke probe (see below). Lang files load per
locale as data; the packer refuses non-plain paths
(`horizon-mod-package` `check_path`: `[a-z0-9_.-]` parts), which
drops exactly one file: `ry_UA.json` (empty `{}`, uppercase `UA`) —
recorded as `lang_skipped_plain_path: 1` in the generator census.

**Carry (generator, data-only).** `tools/gen_content.py` now writes
all 6 jar advancement files verbatim (pretty-printed, same fields)
under `data/mekanismtools/advancement/` and all 79 plain-path-valid
lang files verbatim as jar bytes; census `advancements: 6`,
`lang_files: 79`, `lang_skipped_plain_path: 1`. `gen_content.py
--check` exit 0 (tree matches jar census + stamped stats + Rust
census).

**TDD.** New census test `advancements_and_translations_are_carried`
failed first on the hosted ladder (run 49542381330: 12 passed,
1 failed, the missing advancement file) and passes after the carry
(**13 passed** hosted). It asserts all 6 files' parent/icon/first-item
and title keys, 79 lang files, and per-locale steel-sword/title
read-backs (raw `\uXXXX` escapes as shipped).

**In game (hosted, fail-capable).** Run **49546187644 Success**
(`gh-slice.sh`, branch `test/github-actions-mekanismtools` @
`d2e385d`, released 0.2.110 direct:
`native-7ec3f5b-626a0744739c built`, `EXIT:0`; logs mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49546187644/`).
New first leg (`tools/craft_advancement.py`): revoke-all, empty
inventory → probe not granted (differential); give steel helmet →
`alternate_armor` granted; give steel paxel → `paxel` granted —
parsed via revoke-probe replies ("Revoked the advancement …" vs
"Couldn't revoke advancement [More Armor Types!] … as they don't
have it"). `advancement PASS: alternate_armor and paxel stay
ungranted with an empty inventory and grant on their criterion
items`. SELFTEST inverts the empty-inventory expectation → `FAIL:
SELFTEST expecting alternate_armor granted with empty inventory but
observed not granted (Couldn't revoke advancement [More Armor
Types!] …)`, `EXIT:1` — first failure, before the shield leg.
Trim 240/240, shield blocking, banner, paxel and recipe legs green
in the same hosted run; default `PASS: 72/72 …` + `EXIT:0`.
**No screenshot claim:** hosted text assertions only (pixel counters
run in-log; no PNG is claimed or uploaded).

**Ladder (hosted).** fmt/clippy/test `EXIT:0` (13 passed), package
built in-workflow, check/fits-equivalent native-build `EXIT:0`.
Local package build ×2 byte-identical (383,068 B); `horizon-mod
check` exit 0, `fits --build 7ec3f5b` exit 0 ("7ec3f5b made for").
`verify-sdk-package` 1/1 exit 0 (13 tests read from the hosted
unit log). Package: **383,068 B, sha256
`453d6867abc95a769eefe6cf0a62c3c1e8c5f07efd3df78c32d29c91b362e937`**,
743 entries (659 + 6 advancements + 79 lang − 1 ry_UA skipped +
manifest/runtime deltas), no packed `Cargo.lock`.

### Changelog (0.2.6)

> **0.2.6 — advancements and translations carried.** The jar's six
> advancements (alternate_armor, alternate_tools, not_enough_shielding,
> better_than_netherite, loved_by_piglins, paxel) are carried as data:
> each grants on its inventory_changed criterion item in game
> (alternate_armor and paxel proven with the empty-inventory
> differential false and SELFTEST EXIT:1; three hang under the parent
> mod's root/materials advancements, which the parent port does not
> carry yet, so tree placement waits on the parent). All 79
> plain-path-valid language files are carried verbatim (the jar's
> 80th, ry_UA.json, is an empty file the packer refuses by name).
> Package: 743 entries, **383,068 B**, sha256
> `453d6867abc95a769eefe6cf0a62c3c1e8c5f07efd3df78c32d29c91b362e937`,
> check/fits exit 0 at pin `7ec3f5b`. Not published by this slice.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; test-only Rust change)

## Piglin neutrality carried (0.2.7, 2026-12-15)

Gap 1 residue closed. Pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates exit 0; version 0.2.7 verified unused against
registry main. Gate log:
`ports/_shared/evidence/mekanismtools-piglin/gate.log`.

**Re-gates (short, unchanged).** Gap 2: parent 0.2.41 unchanged —
`blocked(parent-symbol: mekanism:ingot_<metal>)` ×4. Shield pose:
`frame_geometry.rs:426` id check unchanged. Shield plate:
`SpecialKind::Shield` still texture-less. No re-proof legs.

**Surface.** Upstream `ItemRefinedGlowstoneArmor.makesPiglinsNeutral`
returns true for every glowstone stack (tag
`v1.21.1-10.7.19.85`). At this pin the identical answer is tag
membership: `wearing_gold()` (`game/mobs/piglins.rs:127-146`) any()s
over worn stacks in `#minecraft:piglin_safe_armor`, consulting
`Hooks::makes_piglins_neutral` only when a Part listens. The
generator therefore adds the four refined-glowstone pieces to that
tag (`data/minecraft/tags/item/piglin_safe_armor.json`, pack tags
merge with vanilla's golden four) — data-only, no hook needed.

**TDD.** Census test `refined_glowstone_armour_is_piglin_safe`
failed first hosted (run 49551255344: 13 passed, 1 failed) and
passes after the carry (**14 passed**). `gen_content.py --check`
exit 0.

**In game (hosted, parsed, fail-capable).** Run **49575524293
Success** (`gh-slice.sh`, branch @ `016a8bc` + harness commits,
released 0.2.110 direct `native-7ec3f5b-626a0744739c`; logs mirrored
at `ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).
New first leg (`tools/craft_piglin.py`): summoned piglin 8 blocks
north, survival player (piglins ignore creative players — measured),
100-tick reads: bare head closes **8.0 → 1.20** (50 ticks, hostile);
glowstone helmet stays **8.99** (neutral); golden helmet stays
**8.99** (vanilla differential). `piglin neutrality PASS: …`.
SELFTEST inverts the glowstone expectation → `FAIL: glowstone
helmet: SELFTEST expecting hostile close-in but observed distance
8.99 (piglin stayed neutral)`, `EXIT:1` — first failure. Trim
240/240, shield, advancement, banner, paxel and recipe legs green
in the same hosted run; default `PASS: 72/72 …` + `EXIT:0`. Hosted
shield screenshots were read-opened against the parsed assertions
(steel raised = item turned away, the known blocked pose; lowered =
shield low right) and the PNGs then deleted locally per ruling
(hashes in `evidence/mekanismtools/shots-49575524293/shots-manifest.txt`);
no PNG claim is made for the piglin leg itself. Three earlier hosted
attempts on this slice failed harness flakes (creative-mode piglin
non-targeting, helmet equip race, paxel menu-open race) — all kept
in evidence; the paxel helper gained aim/retry/reopen hardening
(assertions unchanged).

**Ladder (hosted).** fmt/clippy/test `EXIT:0` (14 passed); local
package build ×2 byte-identical; `horizon-mod check`/`fits` exit 0.
`verify-sdk-package` 1/1 exit 0. Package: **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**,
744 entries, no packed `Cargo.lock`.

### Changelog (0.2.7)

> **0.2.7 — refined glowstone armour keeps piglins neutral.** The
> four refined glowstone pieces join `#minecraft:piglin_safe_armor`,
> upstream's makesPiglinsNeutral answer expressed as data at this
> pin: a bare-headed player is closed on by a piglin while a
> glowstone-helmet wearer (and the golden-helmet differential) stays
> neutral (parsed entities distance; SELFTEST EXIT:1). Package:
> 744 entries, **383,604 B**, sha256
> `0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`,
> check/fits exit 0 at pin `7ec3f5b`. Not published by this slice.

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; test-only Rust change)

## EMI / recipe-viewer audit-close (evidence-only slice, 2026-12-15)

**No package change, no bump** (0.2.7 bytes stand): the jar's last
uncarried family is `blocked(...)` precise (below), and the short
re-gates are unchanged. Pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Manifest already names this pin at version 0.2.7, so no recut ran.
Gate log: `ports/_shared/evidence/mekanismtools-repop/gate.log`
(licence-gate exit 0, MIT rank 0; dispatch-gate exit 0, ours on main —
Update route; main entry head 0.2.6 `453d6867…`, PR #2353 OPEN for
0.2.7; author repo `AdLf0208/mekanism_tools` resolves). Package
unchanged: **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**,
744 entries, version-inside 0.2.7.

**Jar census (526,620 B, SHA-1 `4433b3ee…50bc`).** Exactly two data
files: `assets/emi/aliases/mekanismtools.json` (2,265 B; 12 paxel
aliases — each paxel also matches its three component tools' names)
and `assets/emi/recipe/defaults/mekanismtools.json` (2,764 B; 82
`added` recipe ids EMI shows by default), plus three Java client
classes (`ToolsAliasMapping`, `ToolsAliases`, `ToolsJEI` — the JEI
route registers the same paxel aliases and anvil-recipe displays;
both are viewer-side code, no further data).

**Pin surface verdict.**
`blocked(no recipe-viewer alias/defaults registration: surface.json (854 hooks) has no ingredient-alias or EMI hook — grep counts 'ingredient alias'=0, 'register_alias'=0, hooks matching alias/emi/viewer/categor are only emissive/light_emission/mod_container_viewers/recipe_book_categories; pin crates grep 'assets/emi' = 0 hits, so no loader reads either file; the namespace fence (horizon-mod-package/src/content.rs `check_namespace`, :76/:98) refuses assets/emi/* in this package (emi is not mekanismtools' namespace nor listed in its manifest namespaces); the built-in Recipes panel is driven by a viewer mod (native_panel.rs:1-7 — panel_items/panel_search pass items and search text TO the mod; surface hook:panel_event is the only panel hook), and the vanilla recipe-book search matches tooltip lines and ids only (recipe_book.rs:594 `collection_matches`) — no content-mod route registers search aliases or EMI default-recipe lists)`.
Rejected alternatives, recorded: carrying the files verbatim is
refused by the fence and would be dead data with no reader; adding
tooltip lines to the paxels would leak search-only aliases into every
tooltip (a deviation, and still no EMI defaults route). These files
belong to a recipe-viewer port; no such port exists in-tree
(`ports/emi`, `ports/jei` absent) and the pin has no EMI/JEI plugin
API. Re-check only at a pin that stamps an alias/defaults surface.

**Short re-gates (unchanged).** Gap 2: parent is now 0.2.44
(415,754 B, `4634bbd2…`) — steel/bronze/refined_glowstone/
refined_obsidian ingot declarations and `c:ingots/<metal>` tags all
still ABSENT (`gap2metals_surface.py` exit 0,
`evidence/mekanismtools-repop/gates-rerun.log`):
`blocked(parent-symbol: mekanism:ingot_<metal>)` ×4. Shield pose:
`frame_geometry.rs:426` still `stack.item == "minecraft:shield"` —
blocked unchanged. Shield plate: `SpecialKind::Shield` still has no
texture field (`special.rs:195`) — blocked unchanged. Paxel
durability scaling: `blocked(paxel-assemble-durability-scaling)`
unchanged (static shaped results stay fresh).

**Standing proof (bytes unchanged).** Hosted run **49575524293
Success** (GitHub backend, `AdLf0208/mekanism_tools`
@ `016a8bc`, released 0.2.110 direct) is this exact package's run:
default `PASS: 72/72 items …` + `EXIT:0` with piglin neutrality,
trim 240/240, shield blocking, advancement, banner, paxel and recipe
legs green in the same run; SELFTEST `FAIL: glowstone helmet:
SELFTEST expecting hostile close-in but observed distance 8.99
(piglin stayed neutral)` + `EXIT:1` (mirrored at
`evidence/github-actions-probes/mekanismtools/run-49575524293/`).
No new hosted run was dispatched: no bytes changed, so per the
brief the standing run is cited per leg. Screenshot PNGs for that
run were read-opened, hashed (`shots-49575524293/shots-manifest.txt`)
and deleted in the piglin slice; none remain on disk. Fresh gates
on final bytes: `check-slice --strict` exit 0,
`check-e2e-logs --strict` 22/22 exit 0, `verify-sdk-package` 1/1
exit 0 (14 tests). Artefacts: none created (hosted-only; no
`target/`, no local export cache for this port).

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else pin re-gates** (gap items 2,
4-residue, 3-residue, and the EMI symbol above — the port's
remaining gaps are exactly the blocked symbols, each awaiting its
parent/pin surface). Trigger: the parent registers any of
steel/bronze/refined_glowstone/refined_obsidian (ingot declaration +
`c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: craft that metal's pickaxe from 3 ingots +
2 sticks through the crafting menu and assert the parsed result
(method id/count/`max_damage` — steel 500, bronze 375,
refined_glowstone 384, refined_obsidian 4096), inputs consumed to 0,
gapped control empty, steel paxel 1000 in the same run, SELFTEST
inversion `EXIT:1`. This fits the data tier (add-on recipes already
carried; only the parent surface was missing). Absent that trigger,
the slice is a short re-gate sweep at the then-current pin: Gap 2
×4, shield pose/plate, paxel scaling, and the EMI
alias/defaults symbol — implement-or-stay-blocked per symbol, no
re-proof legs unless a surface changed.

## Top-up re-gate sweep (audit-close, 2026-12-16)

**No package change, no bump** (0.2.7 bytes stand; PR #2353 merged
2026-12-15T19:25Z and the registry main entry's head is 0.2.7): every
remaining gap is a blocked symbol and nothing landed. Pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates at gate: both exit 0 (MIT rank 0; ours on main,
Update route). Gate log:
`ports/_shared/evidence/mekanismtools-topup/gate.log`.

**Re-gates (short, per symbol).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0): the parent's
  delivered zip is **0.2.51, 418,962 B, sha256
  `c871ddf38bb5698daf5abfd0acb6d679ef9a0e62b81f0e1014bb9e87286537f8`**
  (0.2.44 at the last slice): steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all
  still ABSENT → `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4.
  The tools half stays complete (11 recipes per metal, pickaxe
  `max_damage` 500/375/384/4096 matching the documented table), so the
  recipes remain present-but-uncraftable.
- **Shield pose** — `frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item ==
  "minecraft:shield", frame_geometry.rs:426)` unchanged.
- **Shield plate** — `SpecialKind::Shield` still carries no texture
  field (its branch at `special.rs:296-304` returns banner
  patterns/base colour data only): `blocked(no shield plate texture
  route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` does exist at
  this pin (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:4-13`),
  but its event `PrepareItemCraftEvent` carries only
  `player`/`name`/`pos` (`mod_api_generated.rs:15302`) and the
  dispatch returns early while the result is already set (`:15308`):
  no crafting-grid contents and no result stack to scale →
  `blocked(paxel-assemble-durability-scaling: PrepareItemCraftEvent
  carries no grid or result stack, mod_api_generated.rs:15302-15308)`.
- **EMI alias/defaults** — no ingredient-alias or EMI hook in the
  pin's surface (`sdk.json` 'alias' occurrences 0), and the package
  namespace fence still refuses `assets/emi/*`
  (`horizon-mod-package/src/content.rs:67`): the recorded
  `blocked(no recipe-viewer alias/defaults registration …)` stands.

**Standing proof (bytes unchanged).** Package **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**,
744 entries, version-inside 0.2.7. Hosted run **49575524293 Success**
is this exact package's run (default `PASS: 72/72 items …` + `EXIT:0`,
SELFTEST inversion + `EXIT:1`, mirrored at
`evidence/github-actions-probes/mekanismtools/run-49575524293/`),
cited per leg because no byte changed. No new hosted run was
dispatched. Fresh gates on the unchanged bytes: `check-slice
--strict` exit 0, `check-e2e-logs --strict` 22/22 exit 0,
`verify-sdk-package` 1/1 exit 0 (14 tests). Artefacts: none created
(hosted-only; no local build ran).

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger:
the parent registers any of steel/bronze/refined_glowstone/
refined_obsidian (ingot declaration + `c:ingots/<metal>` tag). Then prove
the osmium leg's shape in a two-delivered-zips game: craft that metal's
pickaxe from 3 ingots + 2 sticks through the crafting menu, assert the
parsed result (id/count/`max_damage` 500/375/384/4096), inputs consumed
to 0, gapped control empty, steel paxel 1000 in the same run, SELFTEST
inversion `EXIT:1`. Otherwise re-gate the blocked symbols above at the
then-current pin/parent; implement-or-stay-blocked per symbol, no
re-proof legs unless a surface changed.

## Top-up re-gate sweep #2 (audit-close, 2026-12-17)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7).
The notes-tail trigger did not fire and every remaining gap is still a
blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup2/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main
lists 0.2.7 first; every PR for the id is merged (latest #2353 `Update
mekanismtools 0.2.7`, merged 2026-12-15T19:25:14Z), no open PR. Author repo
`AdLf0208/mekanism_tools` resolves; its test branch is `b40076b`
(`[skip ci] prepare`, 2026-12-16T18:55Z). No recut: the pin is current.

**Re-gates (short, per symbol; no surface changed).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0): the parent's delivered
  zip is now **0.2.61, 440,555 B, sha256
  `8174c7009e1089d28a47f72d2fc52e2d1cdf117b3bf67ca680fd1d1a98cba587`**
  (0.2.51 at the 2026-12-16 sweep). Steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT**; the 11 tool recipes per metal are present with pickaxe
  `max_damage` 500/375/384/4096 matching the documented table →
  `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4.
- **Shield pose** — `frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose
  JSON branch (`:296-304`) emits only banner patterns/base colour, and the
  renderer (`horizon-client/src/item_render/special.rs:371`, `:618`) draws the
  hardcoded `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — the `prepare_item_craft` hook exists but
  declares `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:9-13`), and the game
  passes only player/name/pos/result
  (`horizon-client/src/game/native_hooks/base.rs:2792-2800`; call sites
  `lan_crafting.rs:356/462/1283` have the grid but do not deliver it):
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 `alias` and 0 `emi` occurrences,
  and the namespace fence (`horizon-mod-package/src/content.rs:67`) still
  refuses `assets/emi/*`: `blocked(no recipe-viewer alias/defaults
  registration …)` unchanged.

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish.

**Hosted state.** No new run was dispatched: no byte changed, so the
standing run is cited per leg (the port's own rule: no re-proof legs unless a
surface changed). Standing PASS: run **49575524293 Success** (GitHub,
released 0.2.110 direct, `native-7ec3f5b-626a0744739c`) on this exact package
(default `PASS: 72/72 items …` + `EXIT:0`; SELFTEST inversion + `EXIT:1`;
mirrored at `ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).
Disclosure: a later run **49825956329** at branch head `f9a55af` (2026-12-16)
went red in the e2e leg on the paxel harness flake — ladder green, then
`debug menu closed mid-case; reopening table` and
`no face of block [6, 80, 2] is visible from here` ×3 →
`FAIL: the paxel recipe check failed` / `EXIT:1`. It is harness-only (the
same package passed the paxel leg in 49575524293) and is recorded for a
future slice to harden `tools/craft_paxel.py`'s reopen path. The brief was
refreshed to the hosted-only wording with the Vision and CI evidence blocks
and passes `check-skills.py --brief`.

Visual: headless (frames unavailable: audit-close slice, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's shield frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full); single backend: no other backend tried (route measured 2026-12-17; no new run dispatched for this audit-close, standing run 49575524293 on GitHub)

Skills: superpowers/using-superpowers,writing-plans,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian
(ingot declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's
shape in a two-delivered-zips game: craft that metal's pickaxe from 3 ingots +
2 sticks through the crafting menu, assert the parsed result (id/count/
`max_damage` 500/375/384/4096), inputs consumed to 0, gapped control empty,
steel paxel 1000 in the same run, SELFTEST inversion `EXIT:1`. Otherwise
re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed. A slice that next touches the hosted harness should also harden the
paxel reopen path (run 49825956329's aim flake).

## Top-up re-gate sweep #3 (audit-close, 2026-12-18)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7,
no open PR). The notes-tail trigger did not fire and every remaining gap is
still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup3/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main
lists 0.2.7 first; `gh pr list --state open --search mekanismtools` is empty.
The next unused version would be 0.2.8; it is not used (no product change).

**Re-gates (short, per symbol; no surface changed).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0): the parent's delivered
  zip is **0.2.61, 440,555 B, sha256
  `8174c7009e1089d28a47f72d2fc52e2d1cdf117b3bf67ca680fd1d1a98cba587`**
  (unchanged since the 2026-12-17 sweep). Steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT**; the 11 tool recipes per metal are present with pickaxe
  `max_damage` 500/375/384/4096 matching the documented table →
  `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4.
- **Shield pose** — `frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:7-13`) and no crafting
  grid: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 `alias` and 0 `emi` occurrences, and
  the namespace fence (`horizon-mod-package/src/content.rs:67`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)`
  unchanged.

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package (default
`PASS: 72/72 items …` + `EXIT:0`; SELFTEST inversion + `EXIT:1`; mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).
The paxel reopen flake of later run **49825956329** remains harness-only and
unhardened; it is left to the slice that next touches the hosted harness.

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate; harden the paxel
reopen path when the harness is next touched.** Same trigger: the parent
registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed. A slice that next touches the hosted harness also hardens
`tools/craft_paxel.py`'s reopen path (run 49825956329's aim flake).

## Top-up re-gate sweep #4 (audit-close, 2026-12-18)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7,
no open PR). The notes-tail trigger did not fire and every remaining gap is
still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup4/gate.log`
(+ `gap2metals-surface.log`).

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first; `gh pr list -R horizon-rust/horizon-mods --state open --search
mekanismtools` is `[]`. Author repo `AdLf0208/mekanism_tools` resolves
(default branch `main`). The next unused version would be 0.2.8; it is not used
(no product change). One writer: no other live session owns the port (no
`mekanismtools` process besides this slice's own gate commands).

**Re-gates (short, per symbol; no surface changed).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0): the parent's delivered
  zip is **0.2.61, 440,555 B, sha256
  `8174c7009e1089d28a47f72d2fc52e2d1cdf117b3bf67ca680fd1d1a98cba587`**
  (unchanged since the 2026-12-17/18 sweeps; the sibling source tree reads
  0.2.62, the delivered zip is what loads). Steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT**; the 11 tool recipes per metal are present with pickaxe
  `max_damage` 500/375/384/4096 matching the documented table and the
  `repairable: #c:ingots/<metal>` stamp →
  `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4.
- **Shield pose** — `frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:371`, `:618`) draws the
  hardcoded `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:9-13`) and the game
  delivers player/name/pos/result only
  (`horizon-client/src/game/native_hooks/base.rs:2799`): no crafting-grid
  stacks → `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 `alias` and 0 `emi` occurrences, and
  the namespace fence (`horizon-mod-package/src/content.rs:67`
  `check_namespace`) still refuses `assets/emi/*`:
  `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar` (the same 72-item tree the
delivered package carries; `verify-sdk-package` agrees byte for byte).

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package (default
`PASS: 72/72 items …` + `EXIT:0`; SELFTEST inversion + `EXIT:1`; mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).
Route dry-run today (nothing dispatched): `GH_ACTIVE_JOBS=30` ≥ limit 20,
Cloudflare platform-ineligible, Sengi 52/8 and Groundbox 16/4 at capacity →
groundbox by utilization ratio; recorded so a future dispatch's backend is
not a surprise.

**Harness note.** The paxel reopen flake (run 49825956329) stays harness-only
and unhardened: `tools/craft_paxel.py` already re-aims ×3 and reopens the
table once, but a post-reopen interact can still report `no face of block
[6, 80, 2] is visible from here`. Proving a hardening needs a hosted run, so
it stays with the slice that next touches the harness, per the notes-tail
rule.

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate; harden the paxel
reopen path when the harness is next touched.** Same trigger: the parent
registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed. A slice that next touches the hosted harness also hardens
`tools/craft_paxel.py`'s reopen path (run 49825956329's aim flake).

## Top-up re-gate sweep #5 + paxel reopen hardening (2026-12-18)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR).
The Gap-2 trigger did not fire at the parent's current delivery, and every remaining gap is
still a blocked symbol at pin **Horizon `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` +
horizon-mixins `e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**. What the
slice did deliver is the harness hardening the notes tail has carried since run 49825956329:
`tools/craft_paxel.py`'s reopen path, proven by hosted run **50303159566**.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries,
version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists 0.2.7 first;
`gh pr list -R horizon-rust/horizon-mods --state open --search mekanismtools` is `[]`. The
next unused version would be 0.2.8; it is not used (no product change). Licence/dispatch
gates both exit 0 (MIT rank 0; ours on main, Update route). One writer: no other live session
owns the port. Gate log: `ports/_shared/evidence/mekanismtools-topup5/gate.log`.

**Re-gates (short, per symbol; no surface changed; `…-topup5/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0, `…-topup5/gap2metals-surface.log`): the
  parent's delivered zip is **0.2.62, 443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`** (0.2.61 at sweeps
  #3/#4). Steel/bronze/refined_glowstone/refined_obsidian ingot declarations and
  `c:ingots/<metal>` tags all still **ABSENT** → `blocked(parent-symbol:
  mekanism:ingot_<metal>)` ×4; the 11 tool recipes per metal stay present-but-uncraftable.
- **Shield pose** — `frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch
  (`:296-304`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route …)`
  unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:7-13`) and the game delivers
  player/name/pos/result only (`horizon-client/src/game/native_hooks/base.rs:2799`): no
  crafting-grid stacks → `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 occurrences of the words `emi` and `alias`; in
  `surface.json` "alias" is only command aliases and Rust type aliases (`kind: "alias"`), and
  the namespace fence (`horizon-mod-package/src/content.rs:67` `check_namespace`) still
  refuses `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

No symbol was expressible, so there is no TDD red-first leg for product code, no new version
and no publish.

**Harness hardening (the notes-tail item; no package bytes touched).**
`tools/craft_paxel.py`:
- a menu that closes mid-case is now detected (`MenuClosed`) and the case **restarts on a
  fresh grid** instead of continuing on a half-placed one (the old reopen kept the table but
  lost the grid, so the case could only fail later with a confusing empty result);
- `open_table` re-reads the table block (replacing it if absent), clears a stale or death
  screen, and rotates the four standing sides (west/east/north/south) with a parsed position
  print, instead of repeating the one aim that run 49825956329 saw fail three times
  (`no face of block [6, 80, 2] is visible from here`);
- `place()` reads the grid back, so a click that did not land fails loudly instead of reading
  as a wrong recipe;
- a deterministic **drill** closes the table once in the first steel case, so every run
  exercises the reopen + restart path (`debug drill: closing the table mid-steel; the reopen
  path must recover` → `debug steel attempt 1: the crafting-table menu closed; restarting the
  case from a fresh grid` → a successful reopen, in run 50303159566).
`tools/craft_piglin.py`: the inverted failure line now carries the hosted SELFTEST gate's
exact marker `(selftest, must fail)` (the current template greps for it; the branch's older
workflow only required a non-zero exit).

**Hosted (Tier G).** The first dispatch routed **Sengi** (`ROUTE_DECISION backend=sengi
kind=full runner_label=sengi-basic-4-ubuntu-2404`, run 50264149515): it stayed **queued for
4 h with no runner pickup**, so it was cancelled. The GitHub re-dispatch printed
`ROUTE_DECISION backend=github kind=full override=--backend (route said groundbox)` but
reused the cancelled run id (`resolve_run_id` prefers any run for the branch sha), so the
workflow was dispatched with the short `gh workflow run` form: run **50303159566**
(workflow_dispatch, `ubuntu-24.04`), **Success**. Ladder fmt/clippy/test `EXIT:0`,
**14 passed**; package built twice byte-identical (`BUILD_CMP=identical`) and
`check`/`fits` `EXIT:0` ("7ec3f5b made for"); `mirror` deployed the package (same 383,604 B /
`0643fde5…`, `package-manifest.txt`). Default e2e **PASS + `EXIT:0`**; SELFTEST leg
**FAIL + `EXIT:1`** at the piglin inversion, carrying the marker.

Visual: screenshots read-open 6 frame(s), sha256 7a2ad514…, 9df6db2c…, 2a1f57b5…, 7598a9be…, ed86fa4d…, 86665380…, verdict recorded, PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full override=--backend); single backend: no other backend produced a job (a sengi-routed dispatch, run 50264149515, stayed queued 4h with no runner pickup and was cancelled)

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed. The paxel reopen path is hardened and proven (run 50303159566), so
that clause is closed.

## Top-up re-gate sweep #6 (audit-close, 2026-12-18)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7,
no open PR). The Gap-2 trigger did not fire at the parent's current delivery,
and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup6/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first; `gh pr list -R horizon-rust/horizon-mods --state open --search
mekanismtools` is `[]`. The next unused version would be 0.2.8; it is not used
(no product change). One writer: no other live session owns the port.

**Re-gates (short, per symbol; no surface changed; `…-topup6/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0,
  `…-topup6/gap2metals-surface.log`): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621
  entries (unchanged since sweep #5). Steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4; the 11 tool
  recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:7-13`), and the dispatch
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 occurrences of the words `alias`
  and `emi`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)`
  unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar` (`…-topup6/census.log`).

No symbol was expressible, so there is no TDD red-first leg, no new version and
no publish. The paxel reopen clause is already closed: `tools/craft_paxel.py`'s
reopen/restart path was hardened and proven in the previous slice (hosted run
50303159566), and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package (default
`PASS: 72/72 items …` + `EXIT:0`; SELFTEST inversion + `EXIT:1`; mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #7 (audit-close, 2026-12-18)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7,
no open PR). The Gap-2 trigger did not fire at the parent's current delivery,
and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup7/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first; `gh pr list -R horizon-rust/horizon-mods --state open --search
mekanismtools` is `[]`. The next unused version would be 0.2.8; it is not used
(no product change). One writer: no other live session owns the port.

**Re-gates (short, per symbol; no surface changed; `…-topup7/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0,
  `…-topup7/gap2metals-surface.log`): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621
  entries (unchanged since sweep #6). Steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4; the 11 tool
  recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296-304`) emits only banner patterns/base colour, while the
  renderer (`horizon-client/src/item_render/special.rs:623/625`) draws the
  hardcoded `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:7-13`), and the dispatch
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` (65,499 B) has 0 occurrences of `alias`
  and `emi`; `surface.json`'s 12 `alias` entries are type aliases
  (`kind: "alias"`), not ingredient aliases; the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)`
  unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar` (`…-topup7/census.log`).

No symbol was expressible, so there is no TDD red-first leg, no new version and
no publish. The paxel reopen clause is already closed: `tools/craft_paxel.py`'s
reopen/restart path was hardened and proven in the previous slice (hosted run
50303159566), and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package (default
`PASS: 72/72 items …` + `EXIT:0`; SELFTEST inversion + `EXIT:1`; mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #8 (audit-close, 2026-12-18)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery, and every remaining gap is still a
blocked symbol at pin **Horizon `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup8/gate.log` (+ `gap2metals-surface.log`,
`regates.log`).

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries,
version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists 0.2.7 first (file sha
`22dd2326…`, all eight versions 0.2.0–0.2.7); `gh pr list -R horizon-rust/horizon-mods --state open
--search mekanismtools` is empty. Carried jar re-hashed: 526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next unused version would be 0.2.8; it is not
used (no product change). One writer: no other live session owns the port.

**Re-gates (short, per symbol; no surface changed; `…-topup8/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0,
  `…-topup8/gap2metals-surface.log`): the parent's delivered zip is **0.2.62, 443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621 entries, pin
  `7ec3f5b…` (unchanged since sweeps #6/#7). Steel/bronze/refined_glowstone/refined_obsidian
  ingot declarations and `c:ingots/<metal>` tags all still **ABSENT** → `blocked(parent-symbol:
  mekanism:ingot_<metal>)` ×4; the 11 tool recipes per metal stay present-but-uncraftable
  (pickaxe `max_damage` 500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch
  (`:296-304`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623-625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-13`), and the dispatch
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no crafting-grid stacks)`
  unchanged.
- **EMI alias/defaults** — `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` or
  `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses `assets/emi/*`:
  `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`.

No symbol was expressible, so there is no TDD red-first leg, no new version and no publish. The
paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing run is cited per
leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**49575524293 Success** (GitHub, released 0.2.110 direct, `native-7ec3f5b-626a0744739c`) on this
exact package: ladder `EXIT:0` with **14 passed**, default e2e `PASS: 72/72 items …` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #9 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery, and every remaining gap is still a
blocked symbol at pin **Horizon `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup9/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (file sha `22dd2326…`); `gh pr list -R horizon-rust/horizon-mods
--state open --search mekanismtools` is `[]`. The next unused version would be
0.2.8; it is not used (no product change). One writer: no other live session
owns the port.

**Re-gates (short, per symbol; no surface changed; `…-topup9/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0,
  `…-topup9/gap2metals-surface.log`): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621
  entries (unchanged since sweeps #6–#8). Steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4; the 11 tool
  recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296-304`) emits only banner patterns/base colour, while the
  renderer (`horizon-client/src/item_render/special.rs:623/625`) draws the
  hardcoded `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-13`), and
  `PrepareItemCraftEvent` carries only `player`/`name`/`pos`
  (`mod_api_generated.rs:15302-15306`), the dispatch returning early when a
  result already exists (`:15308`): no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` (65,503 B) has 0 occurrences of `alias`,
  `emi` or `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`; the manifest
  declares no `namespaces`) still refuses `assets/emi/*`:
  `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar` (`…-topup9/census.log`).

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish. The paxel reopen clause is already closed (hardened and proven
in hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package: ladder `EXIT:0`
with **14 passed**, default e2e `PASS: 72/72 items …` + `EXIT:0`, SELFTEST
inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but
observed distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Top-up re-gate sweep #10 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery, and every remaining gap is still a
blocked symbol at pin **Horizon `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup10/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (all eight versions 0.2.0–0.2.7, owners ours, kind
native-mod); `gh pr list -R horizon-rust/horizon-mods --state open --search
mekanismtools` is `[]`. The next unused version would be 0.2.8; it is not used
(no product change). One writer: no other live session owns the port.

**Re-gates (short, per symbol; no surface changed; `…-topup10/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0,
  `…-topup10/gap2metals-surface.log`): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621
  entries (unchanged since sweeps #6–#9). Steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4; the 11 tool
  recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296-304`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623-625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route …)`
  unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-13`), and
  `PrepareItemCraftEvent` carries only `player`/`name`/`pos`
  (`mod_api_generated.rs:15303-15306`), the dispatch returning early when a
  result already exists (`:15308`): no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 occurrences of `alias`, `emi` or
  `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar` (`…-topup10/census.log`).

No symbol was expressible, so there is no TDD red-first leg, no new version and
no publish. The paxel reopen clause is already closed (hardened and proven in
hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package: ladder `EXIT:0`
with **14 passed**, default e2e `PASS: 72/72 items …` + `EXIT:0`, SELFTEST
inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but
observed distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Top-up re-gate sweep #11 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery, and every remaining gap is still a
blocked symbol at pin **Horizon `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup11/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (all eight versions 0.2.0–0.2.7, kind native-mod, owners ours);
`gh pr list -R horizon-rust/horizon-mods --state open --search mekanismtools` is
`[]`. Author repo `AdLf0208/mekanism_tools` resolves; its test branch is
`341bcb94` (2026-12-18). The carried jar re-hashes to 526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next unused version would be
0.2.8; it is not used (no product change). One writer: no other live session
owns the port.

**Re-gates (short, per symbol; no surface changed; `…-topup11/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0,
  `…-topup11/gap2metals-surface.log`): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621
  entries (unchanged since sweeps #6–#10; the registry main head for mekanism
  is 0.2.61, older than the delivered bytes read here). Steel/bronze/
  refined_glowstone/refined_obsidian ingot declarations and
  `c:ingots/<metal>` tags all still **ABSENT** → `blocked(parent-symbol:
  mekanism:ingot_<metal>)` ×4; the 11 tool recipes per metal stay
  present-but-uncraftable (pickaxe `max_damage` 500/375/384/4096 and
  `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:13`), and the dispatch
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 occurrences of `alias`, `emi` and
  `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar` (`…-topup11/census.log`).

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish. The paxel reopen clause is already closed (hardened and proven
in hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package: ladder `EXIT:0`
with **14 passed**, default e2e `PASS: 72/72 items …` + `EXIT:0`, SELFTEST
inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but
observed distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).
Route snapshot today (nothing dispatched): `GH_ACTIVE_JOBS=19` < limit 20, so
GitHub stays primary.

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close; route snapshot today: GH_ACTIVE_JOBS=19 < 20); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Top-up re-gate sweep #12 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open
PR). The Gap-2 trigger did not fire at the parent's current delivery, and every
remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup12/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (all eight versions 0.2.0–0.2.7); `gh pr list -R
horizon-rust/horizon-mods --state open --search mekanismtools` is `[]`. The next
unused version would be 0.2.8; it is not used (no product change). One writer:
no other live session owns the port.

**Re-gates (short, per symbol; no surface changed; `…-topup12/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0,
  `…-topup12/gap2metals-surface.log`): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621
  entries (unchanged since sweeps #6–#11). Steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)` ×4; the 11 tool
  recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:13`), and the dispatch
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` (65,503 B) has 0 occurrences of `alias`,
  `emi` and `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar` (`…-topup12/census.log`).

No symbol was expressible, so there is no TDD red-first leg, no new version and
no publish. The paxel reopen clause is already closed (hardened and proven in
hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package: ladder `EXIT:0`
with **14 passed**, default e2e `PASS: 72/72 items …` + `EXIT:0`, SELFTEST
inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but
observed distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).
Route snapshot today (nothing dispatched): `GH_ACTIVE_JOBS=8` < limit 20, so
GitHub stays primary.

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close; route snapshot today: GH_ACTIVE_JOBS=8 < 20); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Top-up re-gate sweep #13 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery, and every remaining gap is still a
blocked symbol at pin **Horizon `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup13/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (file sha `22dd2326…`); `gh pr list -R horizon-rust/horizon-mods
--state open --search mekanismtools` is `[]`. Carried jar re-hashed: 526,620 B,
SHA-1 `4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next unused version would
be 0.2.8; it is not used (no product change). One writer: no other live session
owns the port.

**Re-gates (short, per symbol; no surface changed; `…-topup13/regates.log`).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0,
  `…-topup13/gap2metals-surface.log`): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621
  entries, pin `7ec3f5b…` (unchanged since sweeps #6–#12). Steel/bronze/
  refined_glowstone/refined_obsidian ingot declarations and
  `c:ingots/<metal>` tags all still **ABSENT** → `blocked(parent-symbol:
  mekanism:ingot_<metal>)` ×4; the 11 tool recipes per metal stay
  present-but-uncraftable (pickaxe `max_damage` 500/375/384/4096 and
  `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-13`), and
  `native_prepare_item_craft`
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` (65,503 B) has 0 occurrences of `alias`,
  `emi` and `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar` (`…-topup13/census.log`).

No symbol was expressible, so there is no TDD red-first leg, no new version and
no publish. The paxel reopen clause is already closed (hardened and proven in
hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package: ladder `EXIT:0`
with **14 passed**, default e2e `PASS: 72/72 items …` + `EXIT:0`, SELFTEST
inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but
observed distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #14 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery, and every remaining gap is still a
blocked symbol at pin **Horizon `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup14/gate.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (file sha `22dd2326…`, all eight versions 0.2.0–0.2.7); `gh pr list -R
horizon-rust/horizon-mods --state open --search mekanismtools` is `[]`. Carried jar
re-hashed: 526,620 B, SHA-1 `4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next
unused version would be 0.2.8; it is not used (no product change). One writer: no
other live session owns the port.

**Re-gates (short, per symbol; no surface changed).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621 entries (unchanged
  since sweeps #6–#13). Steel/bronze/refined_glowstone/refined_obsidian ingot declarations and
  `c:ingots/<metal>` tags all still **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)`
  ×4; the 11 tool recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:618-625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-15`), and
  `native_prepare_item_craft`
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 occurrences of `alias`, `emi` and
  `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar`.

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish. The paxel reopen clause is already closed (hardened and proven
in hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub, released 0.2.110
direct, `native-7ec3f5b-626a0744739c`) on this exact package: ladder `EXIT:0`
with **14 passed**, default e2e `PASS: 72/72 items …` + `EXIT:0`, SELFTEST
inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but
observed distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).
Route snapshot today (nothing dispatched): `GH_ACTIVE_JOBS=6` < limit 20, so
GitHub stays primary.

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 49575524293; no new run dispatched for this audit-close; route snapshot today: GH_ACTIVE_JOBS=6 < 20); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #15 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery (parent 0.2.62 unchanged), and every
remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup15/gate.log`; re-gates and census:
`ports/_shared/evidence/mekanismtools-topup15/{regates,gap2metals-surface}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (file sha `22dd2326…`, all eight versions 0.2.0–0.2.7); `gh pr list -R
horizon-rust/horizon-mods --state open --search mekanismtools` is `[]`. Carried jar
re-hashed: 526,620 B, SHA-1 `4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next
unused version would be 0.2.8; it is not used (no product change). One writer: no
other live session owns the port.

**Re-gates (short, per symbol; no surface changed).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621 entries (unchanged
  since sweeps #6–#14). Steel/bronze/refined_glowstone/refined_obsidian ingot declarations and
  `c:ingots/<metal>` tags all still **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)`
  ×4; the 11 tool recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-15`), and
  `native_prepare_item_craft`
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 occurrences of `alias`, `emi` and
  `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar`. The coverage table is
unchanged (no family changed).

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish. The paxel reopen clause is already closed (hardened and proven
in hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the standing
run is cited per leg (the port's rule: no re-proof legs unless a surface
changed). Standing PASS: run **49575524293 Success** (GitHub Actions,
`AdLf0208/mekanism_tools`, released 0.2.110 direct, `native-7ec3f5b-626a0744739c`)
on this exact package: ladder `EXIT:0` with **14 passed**, default e2e
`PASS: 72/72 items …` + `EXIT:0`, SELFTEST inversion `FAIL: glowstone helmet:
SELFTEST expecting hostile close-in but observed distance 8.99 (piglin stayed
neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-49575524293/`).
Route snapshot today (nothing dispatched): `GH_ACTIVE_JOBS=17` < limit 20, so
GitHub stays primary.

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 49575524293's frames were examined and deleted in the piglin slice, hashes in ports/_shared/evidence/mekanismtools/shots-49575524293/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 49575524293 on GitHub Actions; no new run dispatched for this audit-close; route snapshot today: GH_ACTIVE_JOBS=17 < 20); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Top-up re-gate sweep #16 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery (parent 0.2.62 unchanged,
sha256 `12e7ea22…`), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup16/gate.log`; re-gates and census:
`ports/_shared/evidence/mekanismtools-topup16/{regates,gap2metals-surface}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (all eight versions 0.2.0–0.2.7); `gh pr list -R
horizon-rust/horizon-mods --state open --search mekanismtools` is `[]`. Carried jar
re-hashed: 526,620 B, SHA-1 `4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next
unused version would be 0.2.8; it is not used (no product change). One writer: no
other live session owns the port.

**Re-gates (short, per symbol; no surface changed).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621 entries (unchanged
  since sweeps #6–#15). Steel/bronze/refined_glowstone/refined_obsidian ingot declarations and
  `c:ingots/<metal>` tags all still **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)`
  ×4; the 11 tool recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:6-15`), and
  `native_prepare_item_craft`
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` has 0 occurrences of `alias`, `emi` and
  `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar`. The coverage table is
unchanged (no family changed).

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish. The paxel reopen clause is already closed (hardened and proven
in hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest
successful run is cited per leg (the port's rule: no re-proof legs unless a
surface changed). Standing PASS: run **50303159566 Success** (GitHub Actions,
`AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that built and deployed this
exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B /
`0643fde5…`), `check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e
`PASS: 72/72 items …` + `EXIT:0`, SELFTEST inversion
`FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).
Route snapshot today (nothing dispatched): `GH_ACTIVE_JOBS=18` < limit 20, so
GitHub stays primary.

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the newest run's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close; route snapshot today: GH_ACTIVE_JOBS=18 < 20); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices (no Rust change; re-gate audit)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #17 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery (parent 0.2.62 unchanged,
sha256 `12e7ea22…`), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route).
Full gate log: `ports/_shared/evidence/mekanismtools-topup17/gate.log`; re-gates and census:
`ports/_shared/evidence/mekanismtools-topup17/{regates,gap2metals-surface,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b…`; delivered `mekanismtools.hmod`
**383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744
entries, version-inside 0.2.7. Registry `mods/mekanismtools.toml` on main lists
0.2.7 first (file sha `22dd2326…`, all eight versions 0.2.0–0.2.7, kind
`native-mod`, owners `["AdLf0208"]`); `gh pr list -R horizon-rust/horizon-mods
--state open --search mekanismtools` is `[]`. Carried jar re-hashed: 526,620 B,
SHA-1 `4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The parent's registry head is
0.2.61, older than the delivered 0.2.62 read here. The next unused version would
be 0.2.8; it is not used (no product change). One writer: no other live session
owns the port (the running `mekanismtools topup slice` job is this session,
`ses_d73d58ac6ffeFXBNvJOSlkPFEX`; the concurrent `mekanism topup slice` owns the
parent port, not this one).

**Re-gates (short, per symbol; no surface changed).**
- **Gap 2 ×4** (`tools/gap2metals_surface.py` exit 0): the parent's delivered zip is **0.2.62,
  443,250 B, sha256
  `12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`**, 621 entries (unchanged
  since sweeps #6–#16). Steel/bronze/refined_glowstone/refined_obsidian ingot declarations and
  `c:ingots/<metal>` tags all still **ABSENT** → `blocked(parent-symbol: mekanism:ingot_<metal>)`
  ×4; the 11 tool recipes per metal stay present-but-uncraftable (pickaxe `max_damage`
  500/375/384/4096 and `repairable: #c:ingots/<metal>` stamped, all matching their documented
  values).
- **Shield pose** — `frame_geometry.rs:424-426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** — `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
  branch (`:296`) emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`:
  `blocked(no shield plate texture route …)` unchanged.
- **Paxel durability scaling** — `prepare_item_craft` still declares
  `fn prepare_item_craft();` with only `out = "result"`
  (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-16`), and
  `native_prepare_item_craft`
  (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: no crafting-grid stacks →
  `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** — `sdk.json` (65,503 B) has 0 occurrences of `alias`,
  `emi` and `register_alias`, and the namespace fence
  (`horizon-mod-package/src/content.rs:67` `check_namespace`) still refuses
  `assets/emi/*`: `blocked(no recipe-viewer alias/defaults registration …)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped
stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar`. The coverage table is
unchanged (no family changed).

No symbol was expressible, so there is no TDD red-first leg, no new version
and no publish. The paxel reopen clause is already closed (hardened and proven
in hosted run 50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest
successful run is cited per leg (the port's rule: no re-proof legs unless a
surface changed). Standing PASS: run **50303159566 Success** (GitHub Actions,
`AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that built and deployed this
exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B /
`0643fde5…`), `check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e
`PASS: 72/72 items …` + `EXIT:0`, SELFTEST inversion
`FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close; route snapshot today: GH_ACTIVE_JOBS=12 < 20); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #18 (audit-close, 2026-12-19)

**No package change, no bump** (0.2.7 bytes stand; registry main head 0.2.7, no open PR). The
Gap-2 trigger did not fire at the parent's current delivery (parent 0.2.62, 443,250 B, sha256
`12e7ea22b71655be1da6125c92e706e4d16e142c059f08603ff93611d9a5f062`, unchanged since sweeps
#6-#17), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**. Licence/dispatch gates: both
exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup18/{gate,regates,gap2metals-surface,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...` (the packed manifest reads 0.2.7 too); delivered
`mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries. Registry
`mods/mekanismtools.toml` on main: blob `22dd2326...`, 16,347 B, kind `native-mod`, owners
`["AdLf0208"]`, head version 0.2.7; `gh pr list -R horizon-rust/horizon-mods --state open --search
mekanismtools` is empty. Carried jar re-hashed: 526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next unused version would be 0.2.8; it is not used
(no product change). One writer: this session (`mekanismtools topup slice`,
`ses_d73cd941cffeyUgSMTaB8Fm8ai`) is the only mekanismtools job; the concurrent `mekanism topup
slice` owns the parent port, not this one.

**Re-gates (per symbol, at this pin/parent).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0): steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still **ABSENT** in the
  parent's delivered zip -> `blocked(parent-symbol: mekanism:ingot_<metal>)` x4; each metal's 11
  tool recipes stay present-but-uncraftable and the pickaxe `max_damage` stamps still match
  500/375/384/4096 with `repairable: #c:ingots/<metal>`.
- **Shield pose** - `crates/horizon-client/src/game/interface/frame_geometry.rs:426` still passes
  `&*stack.item == "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-16`), and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (frames unavailable: evidence-only audit-close, no port bytes changed so no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close; route snapshot today: GH_ACTIVE_JOBS=27 >= 20); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #19 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...`,
unchanged, head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current
delivery (parent **0.2.64, 446,530 B, sha256
`5cbcd6568e2ed64e7356c646ef4c7056f106030f6db6cba7e3896f84d007a481`**, 621 entries, pin
`7ec3f5b...`), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**. Licence/dispatch gates: both
exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup19/{gate,regates,gap2metals-surface,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...`; delivered `mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries. `gh pr list -R
horizon-rust/horizon-mods --state open --search mekanismtools` is empty. The next unused version
would be 0.2.8; it is not used (no product change). One writer: no other live session owns the
port (no mekanismtools process besides this slice's own commands).

**Re-gates (per symbol, at this pin/parent).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0): steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still **ABSENT** in the
  parent's delivered zip -> `blocked(parent-symbol: mekanism:ingot_<metal>)` x4; each metal's 11
  tool recipes stay present-but-uncraftable and the pickaxe `max_damage` stamps still match
  500/375/384/4096 with `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item ==
  "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-15`), and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` and captures frames in the same default e2e leg (`SHOT_DIR`, `ctl screenshot`
in `tools/craft_shield.py` at lines 120/126/131); no harness edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #20 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin
`7ec3f5b...`; it moved from sweep #19's 0.2.64), and every remaining gap is still a blocked symbol
at pin **Horizon `7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**. Licence/dispatch gates: both
exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup20/{gate,regates,gap2metals-surface,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...` (the packed manifest reads 0.2.7 too); delivered
`mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries. Registry
`mods/mekanismtools.toml` on main (GitHub mirror `horizon-rust/horizon-mods`, blob
`22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B): `kind = "native-mod"`, owners
`["AdLf0208"]`, versions 0.2.7 first then 0.2.6 ... 0.2.0; `gh pr list -R horizon-rust/horizon-mods
--state open --search mekanismtools` is empty. Carried jar re-hashed: 526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next unused version would be 0.2.8; it is not
used (no product change). One writer: no other live session owns the port (no mekanismtools
process besides this slice's own commands).

**Re-gates (per symbol, at this pin/parent; `...-topup20/regates.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0): steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still **ABSENT** in the
  parent's delivered zip -> `blocked(parent-symbol: mekanism:ingot_<metal>)` x4; each metal's 11
  tool recipes stay present-but-uncraftable and the pickaxe `max_damage` stamps still match
  500/375/384/4096 with `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item ==
  "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-15`), and the
  dispatch (`horizon-client/src/game/native_hooks/base.rs:2792-2799`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and the namespace fence (`horizon-mod-package/src/content.rs:67`
  `check_namespace`) still refuses `assets/emi/*`: `blocked(no recipe-viewer alias/defaults
  registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `ctl screenshot` in `tools/craft_shield.py` at lines 120/126/131); no harness
edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #21 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin `7ec3f5b...`,
unchanged since sweep #20), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup21/{gate,regates,gap2metals-surface,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...` (the packed manifest reads 0.2.7 too); delivered
`mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries. Registry
`mods/mekanismtools.toml` on main (GitHub mirror, blob
`22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B): `kind = "native-mod"`, owners
`["AdLf0208"]`, head 0.2.7; `gh pr list -R horizon-rust/horizon-mods --state open --search
mekanismtools` is empty. Carried jar re-hashed: 526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc`. The next unused version would be 0.2.8; it is not used
(no product change). One writer: no other live session owns the port (no mekanismtools process
besides this slice's own commands).

**Re-gates (per symbol, at this pin/parent; `...-topup21/regates.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0): steel/bronze/refined_glowstone/
  refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still **ABSENT** in the
  parent's delivered zip -> `blocked(parent-symbol: mekanism:ingot_<metal>)` x4; each metal's 11
  tool recipes stay present-but-uncraftable and the pickaxe `max_damage` stamps still match
  500/375/384/4096 with `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item ==
  "minecraft:shield"` to `held_use_pose`:
  `blocked(held_use_pose shield flag is stack.item == "minecraft:shield", frame_geometry.rs:426)`
  unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-16`), and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `ctl screenshot` in `tools/craft_shield.py` at lines 120/126/131); no harness
edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #22 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin `7ec3f5b...`;
the registry's published head is 0.2.64 sha `5cbcd656...`, so the local 0.2.65 is the newest parent
bytes), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup22/{gate,regates,census,registry}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...`; delivered `mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**; registry
`mods/mekanismtools.toml` on main blob `22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B, head
0.2.7; no open PR; carried jar 526,620 B SHA-1 `4433b3ee...50bc`; one writer (no other
mekanismtools process). The next unused version would be 0.2.8; it is not used (no product change).

**Re-gates (per symbol, at this pin/parent; `...-topup22/regates.log`, `census.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0): steel/bronze/refined_glowstone/refined_obsidian
  ingot declarations and `c:ingots/<metal>` tags all still **ABSENT** in the parent's delivered zip ->
  `blocked(parent-symbol: mekanism:ingot_<metal>)` x4; each metal's 11 tool recipes stay
  present-but-uncraftable and the pickaxe `max_damage` stamps still match 500/375/384/4096 with
  `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item ==
  "minecraft:shield"` to `held_use_pose`: `blocked(held_use_pose shield flag is stack.item ==
  "minecraft:shield", frame_geometry.rs:426)` unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-16`), and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `ctl screenshot` in `tools/craft_shield.py` at lines 120/126/131); no harness
edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #23 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin `7ec3f5b...`,
unchanged since sweeps #20-#22), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup23/{gap2metals-surface,regates,census,registry}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...`; delivered `mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries; registry
`mods/mekanismtools.toml` on main blob `22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B, head
0.2.7; `gh pr list -R horizon-rust/horizon-mods --state open --search mekanismtools` is empty;
carried jar 526,620 B SHA-1 `4433b3ee...50bc`; one writer (no other mekanismtools process). The next
unused version would be 0.2.8; it is not used (no product change).

**Re-gates (per symbol, at this pin/parent; `...-topup23/regates.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0): steel/bronze/refined_glowstone/refined_obsidian
  ingot declarations and `c:ingots/<metal>` tags all still **ABSENT** in the parent's delivered zip
  (621 entries) -> `blocked(parent-symbol: mekanism:ingot_<metal>)` x4; each metal's 11 tool recipes
  stay present-but-uncraftable and the pickaxe `max_damage` stamps still match 500/375/384/4096 with
  `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item == "minecraft:shield"` to
  `held_use_pose`: `blocked(held_use_pose shield flag is stack.item == "minecraft:shield",
  frame_geometry.rs:426)` unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-16`), and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `run("screenshot", ...)` in `tools/craft_shield.py` at lines 120/126/131); no
harness edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #24 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin `7ec3f5b...`,
unchanged since sweeps #20-#23), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup24/{gate,gap2metals-surface}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...`; delivered `mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries; registry
`mods/mekanismtools.toml` on main blob `22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B, head
0.2.7; `gh pr list -R horizon-rust/horizon-mods --state open --search mekanismtools` is empty;
carried jar 526,620 B SHA-1 `4433b3ee...50bc`; one writer (no other mekanismtools process). The next
unused version would be 0.2.8; it is not used (no product change).

**Re-gates (per symbol, at this pin/parent; `...-topup24/gate.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0): steel/bronze/refined_glowstone/refined_obsidian
  ingot declarations and `c:ingots/<metal>` tags all still **ABSENT** in the parent's delivered zip
  (621 entries) -> `blocked(parent-symbol: mekanism:ingot_<metal>)` x4; each metal's 11 tool recipes
  stay present-but-uncraftable and the pickaxe `max_damage` stamps still match 500/375/384/4096 with
  `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item == "minecraft:shield"` to
  `held_use_pose`: `blocked(held_use_pose shield flag is stack.item == "minecraft:shield",
  frame_geometry.rs:426)` unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-16`), and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `run("screenshot", ...)` in `tools/craft_shield.py` at lines 120/126/131); no
harness edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #25 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin `7ec3f5b...`;
unchanged since sweep #20), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup25/{gate,gap2metals-surface,regates,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...` (the packed manifest reads 0.2.7 too); delivered
`mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries; registry
`mods/mekanismtools.toml` on main blob `22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B, head
0.2.7; `gh pr list -R horizon-rust/horizon-mods --state open --search mekanismtools` is empty;
carried jar 526,620 B SHA-1 `4433b3ee...50bc`; one writer (no other mekanismtools process). The next
unused version would be 0.2.8; it is not used (no product change).

**Re-gates (per symbol, at this pin/parent; `...-topup25/regates.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0, `...-topup25/gap2metals-surface.log`): steel/
  bronze/refined_glowstone/refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** in the parent's delivered zip (621 entries) -> `blocked(parent-symbol:
  mekanism:ingot_<metal>)` x4; each metal's 11 tool recipes stay present-but-uncraftable and the
  pickaxe `max_damage` stamps still match 500/375/384/4096 with `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item ==
  "minecraft:shield"` to `held_use_pose`: `blocked(held_use_pose shield flag is stack.item ==
  "minecraft:shield", frame_geometry.rs:426)` unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:621-625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:6-16`), and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` has 0 occurrences of `alias`, `emi` and `register_alias`,
  and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a mod's own
  namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so `assets/emi/*`
  is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `ctl screenshot` in `tools/craft_shield.py` at lines 120/126/131); no harness
edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #26 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin `7ec3f5b...`;
unchanged since sweeps #20-#25), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup26/{gate,gap2metals-surface,regates,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...`; delivered `mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries; registry
`mods/mekanismtools.toml` on main blob `22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B, head
0.2.7; `gh pr list -R horizon-rust/horizon-mods --state open --search mekanismtools` is empty;
carried jar 526,620 B SHA-1 `4433b3ee...50bc`; one writer (no other mekanismtools process). The next
unused version would be 0.2.8; it is not used (no product change).

**Re-gates (per symbol, at this pin/parent; `...-topup26/regates.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0, `...-topup26/gap2metals-surface.log`): steel/
  bronze/refined_glowstone/refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** in the parent's delivered zip (621 entries) -> `blocked(parent-symbol:
  mekanism:ingot_<metal>)` x4; each metal's 11 tool recipes stay present-but-uncraftable and the
  pickaxe `max_damage` stamps still match 500/375/384/4096 with `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item ==
  "minecraft:shield"` to `held_use_pose`: `blocked(held_use_pose shield flag is stack.item ==
  "minecraft:shield", frame_geometry.rs:426)` unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:618-625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  with only `out = "result"` (`horizon-mod-vocab/src/hooks/prepare_item_craft.rs:5-16`), and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `run("screenshot", ...)` in `tools/craft_shield.py` at lines 120/126/131); no
harness edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #27 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin `7ec3f5b...`,
unchanged since sweeps #20-#26), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup27/{gate,gap2metals-surface,regates,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...` (the packed manifest reads 0.2.7 too); delivered
`mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries; registry
`mods/mekanismtools.toml` on main blob `22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B, head
0.2.7; `gh pr list -R horizon-rust/horizon-mods --state open --search mekanismtools` is empty;
carried jar 526,620 B SHA-1 `4433b3ee...50bc`; one writer (no other mekanismtools process). The next
unused version would be 0.2.8; it is not used (no product change).

**Re-gates (per symbol, at this pin/parent; `...-topup27/regates.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0, `...-topup27/gap2metals-surface.log`): steel/
  bronze/refined_glowstone/refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** in the parent's delivered zip (621 entries) -> `blocked(parent-symbol:
  mekanism:ingot_<metal>)` x4; each metal's 11 tool recipes stay present-but-uncraftable and the
  pickaxe `max_damage` stamps still match 500/375/384/4096 with `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item ==
  "minecraft:shield"` to `held_use_pose`: `blocked(held_use_pose shield flag is stack.item ==
  "minecraft:shield", frame_geometry.rs:426)` unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  at `horizon-mod-vocab/src/hooks/prepare_item_craft.rs:13` with only `out = "result"`, and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: `blocked(paxel-assemble-durability-scaling: the hook delivers no
  crafting-grid stacks)` unchanged.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `run("screenshot", ...)` in `tools/craft_shield.py`, invoked at
e2e.sh:520); no harness edit is needed and none was made.

No symbol was expressible, so there is no TDD red-first leg, no new version and no new hosted run.
The paxel reopen clause is already closed (hardened and proven in hosted run 50303159566) and this
slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate.** Same trigger: the
parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag). Then prove the osmium leg's shape in a
two-delivered-zips game: give 3 of that ingot and 2 sticks into the crafting
grid, assert the parsed result slot (`item` = the metal pickaxe, `count` 1,
`max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`;
the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked symbols above at the then-current pin/parent;
implement-or-stay-blocked per symbol, no re-proof legs unless a surface
changed.

## Top-up re-gate sweep #28 (audit-close, 2026-12-21)

**No package change, no bump** (0.2.7 bytes stand; registry main entry blob `22dd2326...` unchanged,
head 0.2.7; no open PR). The Gap-2 trigger did not fire at the parent's current delivery (parent
**0.2.65, 447,595 B, sha256
`a1a08dc3dddc61e0cb93dc9981fe03f7b842b40457e881c18b19b1ba70fa20e7`**, 621 entries, pin `7ec3f5b...`,
unchanged since sweep #20), and every remaining gap is still a blocked symbol at pin **Horizon
`7ec3f5b46c2cd06bff377e8080bffef3e7edff19` + horizon-mixins
`e59da9094f0c2fdda6c627fe9eff22dec6a906f0`**, launcher **0.2.110**.
Licence/dispatch gates: both exit 0 (MIT rank 0; ours on main, Update route). Evidence:
`ports/_shared/evidence/mekanismtools-topup28/{gate,gap2metals-surface,regates,census}.log`.

**Gate.** Manifest `0.2.7` at `7ec3f5b...` (the packed manifest reads 0.2.7 too); delivered
`mekanismtools.hmod` **383,604 B, sha256
`0643fde5a820bd06647df11d9997cf5cc386d6d8cd2dcb297af6ecb429b3af42`**, 744 entries; registry
`mods/mekanismtools.toml` on main blob `22dd2326e6350d95bcc25384827c3bbce3528a6c`, 16,347 B, head
0.2.7; `gh pr list -R horizon-rust/horizon-mods --state open --search mekanismtools` is empty;
carried jar 526,620 B SHA-1 `4433b3ee...50bc`; one writer (no other mekanismtools process). The next
unused version would be 0.2.8; it is not used (no product change).

**Re-gates (per symbol, at this pin/parent; `...-topup28/regates.log`).**
- **Gap 2 x4** (`tools/gap2metals_surface.py` exit 0, `...-topup28/gap2metals-surface.log`): steel/
  bronze/refined_glowstone/refined_obsidian ingot declarations and `c:ingots/<metal>` tags all still
  **ABSENT** in the parent's delivered zip (621 entries) -> `blocked(parent-symbol:
  mekanism:ingot_<metal>)` x4; each metal's 11 tool recipes stay present-but-uncraftable and the
  pickaxe `max_damage` stamps still match 500/375/384/4096 with `repairable: #c:ingots/<metal>`.
- **Shield pose** - `frame_geometry.rs:424-426` still passes `&*stack.item ==
  "minecraft:shield"` to `held_use_pose`: `blocked(held_use_pose shield flag is stack.item ==
  "minecraft:shield", frame_geometry.rs:426)` unchanged.
- **Shield plate** - `SpecialKind::Shield` is still a unit variant
  (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON branch (`:296`)
  emits only banner patterns/base colour, while the renderer
  (`horizon-client/src/item_render/special.rs:623/625`) draws the hardcoded
  `entity/shield/shield_base[_nopattern]`: `blocked(no shield plate texture route ...)` unchanged.
- **Paxel durability scaling** - `prepare_item_craft` still declares `fn prepare_item_craft();`
  at `horizon-mod-vocab/src/hooks/prepare_item_craft.rs:13` with only `out = "result"`, and
  `native_prepare_item_craft` (`horizon-client/src/game/native_hooks/base.rs:2792-2800`) delivers
  player/name/pos/result only: the hook route stays `blocked(paxel-assemble-durability-scaling: the
  hook delivers no crafting-grid stacks)`. **New this sweep:** the mod recipe-kind surface
  (`CraftingRecipeKind`/`CraftingRecipeHandler`: `matches`/`assemble` receive the `CraftingGrid`)
  exists at this pin and already existed at `11cd443`/`0a875da`; it can express upstream
  `PaxelRecipe.assemble()`'s proportional damage scaling (read from the upstream tag:
  `target = clampToInt(result_max * sum(max-damage) / sum(max))` over damageable grid stacks, empty
  result when it rounds to 0). That is a new behaviour family (code Part + 11 recipes + harness),
  not a pin-delta fix, so it is recorded here and proposed as the next slice rather than claimed
  done by this sweep.
- **EMI alias/defaults** - `sdk.json` (65,503 B) has 0 occurrences of `alias`, `emi` and
  `register_alias`, and `check_namespace` (`horizon-mod-package/src/content.rs:67`) admits only a
  mod's own namespaces, vanilla/`c` tags, villager work-block tags and vanilla atlases, so
  `assets/emi/*` is refused: `blocked(no recipe-viewer alias/defaults registration ...)` unchanged.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item ids
match the jar`. The coverage table is unchanged (no family changed).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already launches
with `--offscreen` (lines 277/300/403) and captures frames in the same default e2e leg
(`SHOT_DIR` line 150; `run("screenshot", ...)` in `tools/craft_shield.py` at lines 120/126/131,
invoked at e2e.sh:520); no harness edit is needed and none was made.

No symbol was expressible as a pin-delta fix, so there is no TDD red-first leg, no new version and
no new hosted run. The paxel reopen clause is already closed (hardened and proven in hosted run
50303159566) and this slice touches no harness file.

**Hosted state.** No new run was dispatched: no byte changed, so the newest successful run is
cited per leg (the port's rule: no re-proof legs unless a surface changed). Standing PASS: run
**50303159566 Success** (GitHub Actions, `AdLf0208/mekanism_tools`, `ubuntu-24.04`, the run that
built and deployed this exact package): ladder `EXIT:0` with **14 passed** and 0 clippy warnings,
package built twice byte-identical (`BUILD_CMP=identical`, same 383,604 B / `0643fde5...`),
`check`/`fits` `EXIT:0` (`7ec3f5b made for`), default e2e `PASS: 72/72 items ...` + `EXIT:0`,
SELFTEST inversion `FAIL: glowstone helmet: SELFTEST expecting hostile close-in but observed
distance 8.99 (piglin stayed neutral)` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-50303159566/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 50303159566's frames were examined and deleted in an earlier sweep, hashes in ports/_shared/evidence/mekanismtools/shots-50303159566/shots-manifest.txt), no frames, no visual claim

CI: backend=github (standing run 50303159566 on GitHub Actions; no new run dispatched for this audit-close); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the paxel recipe-kind family.** Trigger (Gap 2): the parent
registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot declaration +
`c:ingots/<metal>` tag) in its delivered zip. Then, in a two-delivered-zips game, give 3 of that
ingot and 2 sticks into the crafting grid and assert the parsed result slot (`item` = the metal
pickaxe, `count` 1, `max_damage`/`durability_left` 500/375/384/4096), take it and read inventory
counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control stays `null`; the steel paxel
crafts 1000 in the same run; SELFTEST inversion `EXIT:1`. Otherwise implement the paxel
recipe-kind family: register `mekanismtools:paxel` (a `CraftingRecipeKind` Part) and carry the
jar's 11 paxel JSONs, with `assemble` applying upstream `PaxelRecipe.assemble()`'s proportional
scaling over the damageable grid stacks. In-game assertion: give a steel axe/pickaxe/shovel each
damaged to half of its own `max_damage` plus 2 iron ingots, craft in the table, and assert the
parsed result slot `durability_left` = 500 (`max_damage` 1000, the half fraction); fresh tools stay
1000; SELFTEST inversion `EXIT:1`.

## Paxel recipe kind + c666da0 re-cut (0.2.8, 2026-12-23)

The paxel family is now the mod's own recipe kind, and the port is re-cut to the campaign pin **Horizon `c666da0ce8ba97d5542e9d321d40f9df10455e29` + horizon-mixins `4b21053b491513f3991272cca1898e39889de06c`**, launcher **0.2.114** (game 26.3 unchanged; 26.4 deferred). Version **0.2.8** was verified unused: registry main head is 0.2.7 (`mods/mekanismtools.toml`), no open `submit/mekanismtools-*` PR. Licence/dispatch gates exit 0 (MIT rank 0; ours on main, Update route). One writer: no other mekanismtools session.

**Re-cut.** `ports/tools/repin-port.sh mekanismtools --apply` moved only the two `[native]` lines and staged `.horizon/sdk/` from `ports/_shared/sdk/c666da0/`; the version stayed 0.2.8 (this slice is the product change). Harness paths re-pointed: `tools/e2e.sh` `CTL` default to `ports/_shared/bin/horizon-c666da0/horizon-ctl`; `tools/armourtrim_check_fits.sh` to `sdk/c666da0/channel` + `fits --build c666da0`; `tools/build-two-mod.sh` to the c666da0/mixins-4b21053b/launcher-0.2.114 pair. README and the `runtime.rs` header name the new pin.

**Breaking-surface check.** The port's code uses `Hooks`, `Registrar`, `CraftingRecipeKind`/`CraftingGrid`/`CraftingRecipeCodec`, `ItemKey`, `ItemStack` and `Wire`. The c666da0 deltas named for this campaign (`ModContainer.facing`, `PlacementSource`, `can_survive`, `living_breathe`, `state_for_placement`, `use_animation`) are not used anywhere in `src/` (grep: 0 hits), and the hosted ladder compiled the package at c666da0 with no source change.

**The paxel kind (`src/paxel.rs`, 0.2.8).** `mekanismtools:paxel` is registered as a `CraftingRecipeKind` Part (`register_crafting_recipe_serializer`), decoding the jar's 11 carried paxel JSONs (pattern/keys/result/max_damage). `matches` is shaped matching over the owned grid (plain then mirrored, bounding-box aligned). `assemble` implements upstream `PaxelRecipe.assemble()`: for every damageable grid stack it sums `max - damage` and `max`, then `runtime::paxel_durability` keeps `result_max * kept / total`, truncated toward zero as upstream's `MathUtils.clampToInt` does, and returns no result when that rounds to 0. This closes the 0.2.3 residue `blocked(paxel-assemble-durability-scaling)` that a static shaped result could not express: a paxel made from damaged tools now keeps the tools' remaining fraction.

**TDD.** The kind's four unit tests (`the_steel_recipe_matches_and_scales_the_component_tools` - fresh 0, half-damaged 500 of 1000, all-broken None - `a_wrong_ingredient_or_shape_does_not_match`, `the_pattern_matches_mirrored_like_vanilla_shaped_recipes`, `the_value_round_trips_through_write`) plus the runtime durability tests; the hosted ladder ran **19 tests**, 0 failed.

**In game (hosted, parsed, fail-capable).** Run **51363622891 Success** (`gh-slice.sh`, branch `test/github-actions-mekanismtools`, `ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04`; logs mirrored at `ports/_shared/evidence/github-actions-probes/mekanismtools/run-51363622891/`):
- `paxel recipe PASS: all 11 paxels craft from their own axe + pickaxe + shovel + 2 rods (iron ingots for steel) with parsed output id/count/max_damage, grid empty and inputs consumed; mixed-materials and wrong-rod steel controls stay empty; half-damaged steel tools keep half the paxel's durability (500 of 1000)` - the half-damaged case is the proportional assemble this slice adds (a shaped recipe would return 1000).
- The attack differential is proven with the game's own attack record: the steel sword swing reads `{"amount":7.0,"scale":1.0,"crit":false,"landed":true,"dealt":6.888}` and the zombie loses exactly 6.888 (the stick control stays at or below 2).
- Default leg `PASS: 72/72 items ...` + `EXIT:0`; `SELFTEST=1` leg `FAIL: the piglin neutrality check failed` + `EXIT:1` (the harness's documented first inversion).
- A diagnostic non-sword axe probe (added to separate "attribute missing" from "sweep path") never registered an attack record at this pin - `ctl attack` found the target but the click produced no melee hit, 6/6 attempts - while the sword hit 6.888 in the same run. Recorded pin quirk, non-fatal; the sword is the asserted weapon.

**Ladder (hosted, run 51363622891, all in the one workflow).** fmt `EXIT:0`; tests **19 passed**, 0 failed; clippy `EXIT:0`, 0 warnings; package built **twice byte-identical** (`BUILD1_SHA256 = BUILD2_SHA256`); `horizon-mod check` `EXIT:0`; `horizon-mod fits --build c666da0` `EXIT:0` ("c666da0 made for"). Package: **391,585 B, sha256 `3d9d895f8d115c3cccc7e0ff20f14606f87b48614ab392a01f57a33ac340f8b1`**, deployed to `mekanismtools.hmod` by `gh-slice.sh mirror`.

**Shots.** Six frames from the shield-blocking leg (`e2e-shots-51363622891`), read-opened against the parsed assertions: steel lowered = shield low right, steel raised = item turned away across the body with no plate (the documented `blocked(held_use_pose …)` pose), released = lowered again; vanilla lowered/raised/released show the oak plate raised then lowered. Verdicts and sha256 hashes recorded in `ports/_shared/evidence/mekanismtools/shots-51363622891/shots-verdict.txt` (+ `shots-manifest.txt`); the PNGs were deleted locally afterwards.

### Changelog (0.2.8)

> **0.2.8 - the `mekanismtools:paxel` crafting recipe kind; re-cut to pin `c666da0`.** The eleven
> paxel recipes now decode through the mod's own `CraftingRecipeKind` Part instead of a shaped
> shortcut: assembling from damaged axe/pickaxe/shovel keeps the tools' remaining durability
> fraction (`kept = result_max * sum(max - damage) / sum(max)`, upstream's `clampToInt`
> truncation, no result when it rounds to 0), proven in game (half-damaged steel tools -> 500 of
> 1000). The manifest moves to Horizon `c666da0` + mixins `4b21053b` (launcher 0.2.114, game 26.3);
> no source change was needed for the breaking surface. Everything else is unchanged: 72 items,
> stamps, 82 recipes, trims, advancements, lang. Package: **391,585 B**, sha256
> `3d9d895f8d115c3cccc7e0ff20f14606f87b48614ab392a01f57a33ac340f8b1`, 19 tests, check/fits exit 0
> at `c666da0`. Not published by this slice.

Visual: screenshots read-open 6 frame(s), sha256 95b778dc1e1103cbcdb97781a84154b487f168938b83ce9a24d3096e0df51e3d 82268ddc04103147001436f0639d9ba252a58f1e70f1bfec18cf17d972fa8cd8 e127fc038d80a80380f5882bb6a4aba1a71b9d6f40d53fe356f5a3c4043cfaeb 64ee51030ae997025534642540671995765d962090fcd76753f5bed9d3db3768 99a5cd5e0a2c6219e3b32c6c0997a4a28c90bec066689ba54b772cd0beb6f57d 3a607a3c4961094d993a6275e6693ed6a26f605e1143e707b7022e1808401dc8, verdict recorded, PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full run=51363622891 runner_label=ubuntu-24.04); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices

## c666da0 blocked-family re-gate (shield plate first), evidence-only (2026-12-23)

Re-gate of every standing blocked family at the campaign pin **Horizon
`c666da0ce8ba97d5542e9d321d40f9df10455e29` + horizon-mixins
`4b21053b491513f3991272cca1898e39889de06c`**, launcher **0.2.114** (game 26.3), against
the new surface this brief names: `register_special_model_renderer`, `standalone_models`,
`register_item_models` and the client menu/screen hooks. **No package change, no bump**
(0.2.8 bytes stand: **391,585 B, sha256
`3d9d895f8d115c3cccc7e0ff20f14606f87b48614ab392a01f57a33ac340f8b1`**, 745 entries,
version-inside 0.2.8, pin c666da0/4b21053b), **no new hosted run**: standing run
51363622891 built and e2e'd exactly these bytes at c666da0.

**Gate (all exit 0; `evidence/mekanismtools-topup29/gate.log`).** licence-gate
`MIT status=ported -> dispatchable`; dispatch-gate `OURS on main (status=ported): publish an
Update, never an Add`. Registry reads (`gh pr list … --search mekanismtools`, the contents
API) were **DELAYED by network failures** (connection reset / TLS handshake timeout, three
attempts) - an observation delay, not a result; the brief's verified state is 0.2.8
published via PR with main possibly lagging at 0.2.7, and the dispatch gate's local
registry state is ours on main. One writer: no other mekanismtools process.

**Shield plate - still `blocked(...)` at c666da0, each new hook ruled out
(`evidence/mekanismtools-topup29/regates.log`):**
- `register_special_model_renderer` exists (`hook:register_special_model_renderer`), but a
  part is a pack item model or a nested item stack, tints apply only to model parts
  (`horizon-mod-vocab/src/client/special_model_renderers.rs:63-96`); a nested stack resolves
  under the one fixed `display` the part names (same file :69-77) and ignores tints (:87-92).
- The shield geometry is the baked entity layer `minecraft:shield#main`
  (`horizon-client/src/item_render/special.rs:35`), not a pack item model, so a registered
  special part cannot name it.
- `SpecialKind::Shield` is still a unit variant with no texture field
  (`horizon-assets/src/item_model/special.rs:44`, parsed `:195`), and its renderer still draws
  the hardcoded `entity/shield/shield_base[_nopattern]`
  (`horizon-client/src/item_render/special.rs:619-651`).
- A nested vanilla-shield part would draw the vanilla oak plate with no tint control and one
  fixed display context; a from-scratch pack plate would replace the shield's geometry and
  its banner/pattern layers wholesale (a regression of the shipped decoration feature).
- `standalone_models` only bakes extra pack models, and `register_item_models` only adds a
  node type that resolves ordinary models; neither gives an entity layer a pack model id.
- Verdict: `blocked(no shield plate texture route at c666da0: registered-special parts name
  pack item models or nested stacks; shield geometry is entity layer minecraft:shield#main;
  SpecialKind::Shield hardcodes entity/shield/shield_base[_nopattern] with no texture field;
  a nested shield stack has no tint control and one fixed display context)`.

**Shield pose - unchanged:** `blocked(held_use_pose shield flag is stack.item ==
"minecraft:shield", frame_geometry.rs:459)`; `held_use_pose` turns a Block use of any
non-vanilla-shield item across the body (`horizon-client/src/game/items/item_use.rs:717-729`),
and `use_animation` cannot set that flag.

**Client menus/screens (named in the brief):** the hooks exist at c666da0
(`mod_screen_open`/`mod_screen_close`, `menu_button_click`, `creative_tabs`,
`recipe_book_place`), but this port has no menu or screen - its only Part is the
`mekanismtools:paxel` crafting recipe kind - so no blocked family of this port binds them.

**Gap 2 x4 - unchanged** (`tools/gap2metals_surface.py` exit 0,
`evidence/mekanismtools-topup29/gap2metals-surface.log`): the parent's delivered zip is
**0.2.67, 460,930 B, sha256 `653a383670b94a5b8de407f71bc5f23aa0ccbf8bb88c545d0f88a3483dfc388e`**,
641 entries at c666da0; steel/bronze/refined_glowstone/refined_obsidian ingot declarations and
`c:ingots/<metal>` tags all still ABSENT -> `blocked(parent-symbol: mekanism:ingot_<metal>)`
x4; the 11 tool recipes per metal stay present-but-uncraftable with pickaxe `max_damage`
500/375/384/4096 and `repairable: #c:ingots/<metal>`.

**EMI alias/defaults - unchanged:** `sdk.json` at c666da0 has no ingredient-alias/EMI
surface (its `alias` hits are `Command::alias`; 0 `register_alias`), and `check_namespace`
(`horizon-mod-package/src/content.rs:90`) admits own namespaces, vanilla/`c` tags, vanilla
atlases, villager POI and golem heads only, so `assets/emi/*` is refused:
`blocked(no recipe-viewer alias/defaults registration)`.

**Paxel durability scaling - closed at 0.2.8** (the `mekanismtools:paxel` recipe kind,
`src/paxel.rs`), not re-opened.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item
ids match the jar` (`evidence/mekanismtools-topup29/census.log`).

**Harness (owner screenshot ruling, checked before any edit).** `tools/e2e.sh` already
launches with `--offscreen` (lines 277/300/403) and captures frames in the same default leg
(`SHOT_DIR` line 150; `run("screenshot", ...)` in `tools/craft_shield.py` at 120/126/131,
invoked at e2e.sh:520); no harness edit was needed and none was made.

**Standing proof (bytes unchanged).** Hosted run **51363622891 Success** at c666da0
(`AdLf0208/mekanism_tools`, `ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04`;
mirrored at `evidence/github-actions-probes/mekanismtools/run-51363622891/`): ladder fmt/clippy
`EXIT:0`, **19 tests passed**, package x2 byte-identical (`BUILD_CMP=identical`, 391,585 B /
`3d9d895f…`), `CHECK_EXIT=0`, `FITS_EXIT=0`; default e2e `PASS: 72/72 items …` + `EXIT:0`;
SELFTEST `FAIL: glowstone helmet: …` + `EXIT:1`.

Visual: headless (evidence-only blocked re-gate: no port byte changed and no in-game leg ran, so no new e2e run was dispatched), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 51363622891 runner_label=ubuntu-24.04; no new run dispatched for this evidence-only re-gate); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate of the blocked rows.** Trigger (Gap 2):
the parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag) in its delivered zip. Then, in a two-delivered-zips
game, give 3 of that ingot and 2 sticks into the crafting grid and assert the parsed result
slot (`item` = the metal pickaxe, `count` 1, `max_damage`/`durability_left` 500/375/384/4096),
take it and read inventory counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control
stays `null`; the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked rows at the then-current pin - shield plate
(`blocked(no shield plate texture route …)`: implementable only when a mod part can name the
baked shield layer or carry its own tint over it), shield pose
(`blocked(held_use_pose shield flag …)`), Gap 2 x4 and the EMI alias row - implement-or-stay-blocked
per symbol, no re-proof legs unless a surface changed. The concrete shield assertion when the
plate ever becomes expressible: hold the steel shield raised in the default `--offscreen` leg,
capture the frame, assert the raised steel held-item region differs from the vanilla raised
frame in the plate texture region (parsed pixel diff), read-open the frame, and keep the
`SELFTEST=1` inversion (`EXIT:1`) expecting the lowered frame.

## c666da0 re-gate: Gap 2 metals + shield plate rows, evidence-only (2026-12-23)

**No package change, no bump** (0.2.8 stands, published via PR #3762: **391,585 B, sha256
`3d9d895f8d115c3cccc7e0ff20f14606f87b48614ab392a01f57a33ac340f8b1`**, 745 entries,
version-inside 0.2.8, pin c666da0/4b21053b; registry `mods/mekanismtools.toml` on main lists
0.2.8 first). The Gap-2 trigger did not fire and the shield rows are unchanged at pin
**Horizon `c666da0ce8ba97d5542e9d321d40f9df10455e29` + horizon-mixins
`4b21053b491513f3991272cca1898e39889de06c`**, launcher **0.2.114** (game 26.3; 26.4
deferred). No new hosted run: the standing c666da0 run 51363622891 built and e2e'd exactly
these bytes, so it is cited per leg. Evidence:
`ports/_shared/evidence/mekanismtools-topup30/{gap2metals-surface}.log` (plus the gate
reads recorded in this section).

**Gate (both exit 0).** `licence-gate.py`: `mekanismtools: MIT status=ported ->
dispatchable`; `dispatch-gate.py`: `OURS on main (status=ported): publish an Update, never
an Add`. Registry entry on main: blob `63a772968297e7c15a371d51e29259ea02cdf749`, 17,188 B,
`kind = "native-mod"`, owners `["AdLf0208"]`, head 0.2.8 (`sha256`
`3d9d895f…`, the delivered bytes); `gh pr list -R horizon-rust/horizon-mods --state open
--search mekanismtools` is empty. Carried jar re-hashed: 526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc`. One writer: no other mekanismtools process.

**Gap 2 x4 - unchanged, blocked** (`tools/gap2metals_surface.py` exit 0, log above). The
parent's delivered zip is **0.2.67, 460,930 B, sha256
`653a383670b94a5b8de407f71bc5f23aa0ccbf8bb88c545d0f88a3483dfc388e`**, 641 entries, pin
c666da0. Per metal: `mekanism:ingot_<metal>` declaration ABSENT
(`data/mekanism/horizon/item/ingot_<metal>.json` missing, near matches `[]`), `c:ingots/<metal>`
tag ABSENT (`data/c/tags/item/ingots/<metal>.json` missing) -> `blocked(parent-symbol:
mekanism:ingot_<metal>)` for steel/bronze/refined_glowstone/refined_obsidian. The tools half
stays complete and gated: 11 recipes per metal present-but-uncraftable, each pickaxe
declaration stamps `max_damage` 500/375/384/4096 (all matching the documented table) and
`repairable: #c:ingots/<metal>`. **No metal pickaxe family was implemented**: the brief's
trigger (parent registers the ingot declaration **and** the tag) did not fire, so there is
no TDD red-first leg and no in-game craft leg (the ingot ids do not exist to give).

**Shield plate - unchanged, blocked.** `SpecialKind::Shield` is still a unit variant with no
texture field (`horizon-assets/src/item_model/special.rs:44/112`, parsed `:195`) whose JSON
branch (`:296-304`) emits only banner patterns/base colour, while the renderer
(`horizon-client/src/item_render/special.rs:618-651`) draws the hardcoded baked entity
layers `entity/shield/shield_base[_nopattern]` (the shield geometry is the entity layer
`minecraft:shield#main`, same file `:35`). The brief's new surface is ruled out at c666da0:
a `register_special_model_renderer` part draws a pack item model or a nested stack
(`SpecialPartContent`, `horizon-mod-vocab/src/client/special_model_renderers.rs:63-96`),
tints apply only to model parts (never a nested `Stack` part) and a nested stack resolves
under the one fixed `display` its part names; `standalone_models` only bakes extra pack
models (`horizon-mod-vocab/src/hooks/standalone_models.rs`) and `register_item_models` only
adds a node type resolving ordinary models
(`horizon-mod-vocab/src/hooks/register_item_models.rs`); none gives an entity layer a pack
model id. -> `blocked(no shield plate texture route ...)` unchanged.

**Shield pose - unchanged, blocked:** `blocked(held_use_pose shield flag is stack.item ==
"minecraft:shield", frame_geometry.rs:457-459)`; `held_use_pose` turns a Block use of any
non-vanilla-shield item across the body (`horizon-client/src/game/items/item_use.rs:716-730`)
and `use_animation` cannot set that flag.

**Client menu/screen hooks (named in the brief):** they exist at c666da0
(`mod_screen_open`/`mod_screen_close`, `menu_button_click`, `creative_tabs`,
`recipe_book_place`), but this port has no menu or screen - its only Part is the
`mekanismtools:paxel` crafting recipe kind - so no blocked family of this port binds them.

**Paxel durability scaling:** closed at 0.2.8 (the `mekanismtools:paxel` recipe kind,
`src/paxel.rs`), not re-opened.

**Jar census (read-only).** `tools/gen_content.py --check` exit 0: `stamped stats match the
documented table for 72 items`, `content tree matches the jar census`, `Rust census: 72 item
ids match the jar`. The coverage table is unchanged (no family changed).

**Hosted state.** No new run was dispatched (no byte changed; no re-proof legs unless a
surface changed). Standing PASS: run **51363622891 Success** (GitHub Actions,
`AdLf0208/mekanism_tools`, `ROUTE_DECISION backend=github kind=full runner_label=ubuntu-24.04`)
on exactly these bytes: ladder fmt/clippy `EXIT:0`, **19 tests passed**, package built twice
byte-identical, `CHECK_EXIT=0`/`FITS_EXIT=0`, default e2e `PASS: 72/72 items ...` + `EXIT:0`,
`SELFTEST=1` leg `FAIL ...` + `EXIT:1` (mirrored at
`ports/_shared/evidence/github-actions-probes/mekanismtools/run-51363622891/`).

Visual: headless (evidence-only blocked re-gate: no port byte or pin surface changed, so no in-game leg ran and no new e2e run was dispatched; the standing run 51363622891's shot hashes are recorded in ports/_shared/evidence/mekanismtools/shots-51363622891/shots-manifest.txt), no frames, no visual claim

CI: backend=github (ROUTE_DECISION backend=github kind=full as recorded for the standing run 51363622891 runner_label=ubuntu-24.04; no new run dispatched for this evidence-only re-gate); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices,rust-review (audit; no Rust change)

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate of the blocked rows.** Trigger (Gap
2): the parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag) in its delivered zip. Then, in a two-delivered-zips
game, give 3 of that ingot and 2 sticks into the crafting grid and assert the parsed result
slot (`item` = the metal pickaxe, `count` 1, `max_damage`/`durability_left` 500/375/384/4096),
take it and read inventory counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control
stays `null`; the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked rows at the then-current pin - shield plate
(`blocked(no shield plate texture route ...)`: implementable only when a mod part can name
the baked shield layer or carry its own tint over it), shield pose
(`blocked(held_use_pose shield flag ...)`), Gap 2 x4 and the EMI alias row -
implement-or-stay-blocked per symbol, no re-proof legs unless a surface changed.

## ee172b7 re-cut (0.2.9) + Gap 2 / shield / EMI re-gate (2026-12-24)

Re-cut to campaign pin **Horizon `ee172b7b26ebc080a62d0914363e5e3c4de68c84` +
horizon-mixins `4b21053b491513f3991272cca1898e39889de06c`**, launcher **0.2.123**, game
**26.4.1** (`ports/tools/repin-port.sh mekanismtools --bump patch --apply`: version **0.2.9**,
SDK staged `.horizon/sdk/` build `ee172b7b…`, game `26.4.1`). Delivered package: **391,620 B,
sha256 `12a80b8dc18d25d2009f5cee1a051fe274aa84ba085918d96ecb61c188cc8365`**, 745 entries,
version-inside 0.2.9. Evidence:
`ports/_shared/evidence/mekanismtools/repin-ee172b7/{gate,regates,registry,gap2metals-surface,prepare,dispatch,dispatch-run2,mirror-run1,mirror-run2,run1-diagnosis}.log`
and the hosted mirrors `ports/_shared/evidence/github-actions-probes/mekanismtools/run-51604263818/`
(red) and `run-51610282437/` (green).

**Gate (all exit 0).** `licence-gate.py mekanismtools` -> `MIT status=ported -> dispatchable`;
`dispatch-gate.py mekanismtools` -> `licence -> MIT: ok`, `registry -> OURS on main
(status=ported): publish an Update, never an Add`. Registry main head is 0.2.8, no open PR
for mekanismtools, repo `AdLf0208/mekanism_tools`. Carried jar unchanged: 526,620 B, SHA-1
`4433b3eec0a5a0bf415d873e710a1cecea5850bc`. `tools/gen_content.py --check` exit 0:
`stamped stats match the documented table for 72 items`, `content tree matches the jar
census`, `Rust census: 72 item ids match the jar`. One writer: no other mekanismtools
process.

**Gap 2 x4 - unchanged, blocked at ee172b7** (`tools/gap2metals_surface.py` exit 0,
`gap2metals-surface.log`). Parent delivered zip `ports/mekanism/mekanism.hmod` is **0.2.69,
463,720 B, sha256 `f2c89ab9dc92b4a68a49d734cbc68e4ccadc6e74f70c41cdeb2ae7e2cb33be86`**, 641
entries, pin c666da0; steel/bronze/refined_glowstone/refined_obsidian ingot declarations
ABSENT (`data/mekanism/horizon/item/ingot_<metal>.json` missing) and `c:ingots/<metal>` tags
ABSENT in the parent zip. The tools side stays complete: 11 recipes per metal
present-but-uncraftable, pickaxe `max_damage` 500/375/384/4096 matching the documented table
and `repairable: #c:ingots/<metal>`. **No metal pickaxe family was implemented** (the brief
trigger - parent ingot declaration + tag - did not fire), so there is no metal TDD red-first
leg and no metal in-game craft leg.

**Shield plate - unchanged, blocked at ee172b7** (`regates.log`): `SpecialKind::Shield` is a
unit variant with no texture field (`horizon-assets/src/item_model/special.rs:38-46/110-114/195/296-304`);
the renderer hardcodes the baked entity layers `entity/shield/shield_base[_nopattern]`
(`horizon-client/src/item_render/special.rs:618-651`), shield geometry is entity layer
`minecraft:shield#main` (`:35`); registered special parts draw only pack resource models or
nested stacks (`horizon-mod-vocab/src/client/special_model_renderers.rs:63-96`); the new
ee172b7 `item_tint_source` colours greyscale model tints only and `render_hand` is
first-person hand geometry only. Verdict: `blocked(no shield plate texture route at ee172b7:
SpecialKind::Shield unit variant no texture field; renderer hardcodes
entity/shield/shield_base[_nopattern]; registered-special parts draw pack resource models or
nested stacks, not entity layers; item_tint_source tints model quads only; render_hand is
first-person hand only)`.

**Shield pose - unchanged, blocked:** `blocked(held_use_pose shield flag is stack.item ==
minecraft:shield, frame_geometry.rs:455-460)`; `held_use_pose`
(`horizon-client/src/game/items/item_use.rs:762-773`); ee172b7 `use_animation_v2` changes
only the animation and `set_player_pose` poses the body visually, neither sets the shield
flag.

**EMI alias/defaults - unchanged, blocked:** no ingredient-alias or recipe-viewer
registration at ee172b7, and `check_namespace`
(`horizon-mod-package/src/content.rs:88-142`) refuses `assets/emi/*` ->
`blocked(no recipe-viewer alias/defaults registration)`.

**ee172b7 delta:** the 23 added hooks (listed in `regates.log`) give no shield plate route,
shield use-pose flag or recipe-viewer alias surface; `crafting_recipes.rs` is identical
c666da0 -> ee172b7; paxel durability scaling stays closed at 0.2.8.

**Harness / hosted runs (GitHub Actions, `AdLf0208/mekanism_tools`).**
- Red run **51604263818** (head `f4029ad37a98f194195c660f751d1ba9eb55d131`,
  `ROUTE_DECISION backend=github kind=full override=--backend`, route said github): ladder
  success (fmt `EXIT:0`, clippy 0 warnings `EXIT:0`, **19 tests passed**, package x2
  identical 391,620 B / `12a80b8d…`, `CHECK_EXIT=0`, `FITS_EXIT=0`), e2e failed at the
  pickaxe-on-log differential with a harness aim/reach setup error (`block [1, 80, 1] is 5.7
  blocks away, out of reach (4.5); goto it first`) right after `settle_for_break` read
  `xz=0.5,2.5`; `aim_block_impl` and held/aab physics are identical c666da0 -> ee172b7.
  Fix: `break_ready` helper in `tools/e2e.sh` logs state/aim/break each setup and retries
  **only** aim/reach setup errors (`out of reach|no face of block|there is no block|no
  player`); break/timeout product results are returned untouched and the assertions are
  unchanged; SELFTEST untouched. Pushed as `aa8f5217fb43312f095cc0525db6c55f52befaa6`
  (`[skip ci]`).
- Green run **51610282437** (head `aa8f5217…`, `ROUTE_DECISION backend=github kind=full
  run=51610282437 runner_label=ubuntu-24.04`): **Success** (ladder + e2e). fmt `EXIT:0`,
  clippy **0 warnings** `EXIT:0`, **19 tests passed; 0 failed**, package built twice
  byte-identical (`BUILD_CMP=identical`, 391,620 B, sha256
  `12a80b8dc18d25d2009f5cee1a051fe274aa84ba085918d96ecb61c188cc8365`), `CHECK_EXIT=0`,
  `FITS_EXIT=0`; default e2e `PASS: 72/72 items ...` + `EXIT:0` (break_ready attempt 1
  succeeded on all four phases: pickaxe-on-stone 11 ticks, paxel-on-log 13 ticks,
  pickaxe-on-log timed out at 16 ticks, paxel-on-dirt 2 ticks); SELFTEST `FAIL: glowstone
  helmet: SELFTEST expecting hostile close-in but observed distance 9.99 (piglin stayed
  neutral) (selftest, must fail)` + `EXIT:1`; `SHOT_GATE=PASS run=51610282437
  mod=mekanismtools frames=6` (`screenshot gate: 6 PNG frame(s) captured in the default e2e
  leg`).

**Screenshots (same default e2e leg).** 6 frames downloaded by `gh-slice.sh mirror` into
`ports/_shared/evidence/mekanismtools/shots-51610282437/`, read-open against the parsed
`shield blocking PASS: ...` assertion, verdict + sha256 recorded in `shots-verdict.txt`
(`shots-manifest.txt` keeps the hashes), PNGs deleted locally (0 PNGs left in the dir); the
failed run 51604263818 shots dir was removed (`SHOT_GATE=SKIP`).

Visual: screenshots read-open 6 frame(s), sha256 22fee79b83737762c7c6073f5a26b8882885d6e1a9a6eff802d1f9bdfc84fd8a a5a2feb41949d41de204a7f21e99b3b2a6bcbf6c2b10dd1bd59acdb7a095e273 2ec36747d5840f02c4ef91e52bd1d2925fa3e37038c40e39420271707e7fbabb fe9dc11d8641c96284a8197fb9b725c58f1a3e4a2ab76403010e6ae26fbfc7d8 ef3f77c1bf00c688290d24b747ce1ad573ed0b2be3a717bb595e3647022ec105 a636924e55cea16b7854b2501b0678967c91d9db839169c533e4bec29127ae9c, verdict recorded, PNGs deleted

CI: backend=github (ROUTE_DECISION backend=github kind=full run=51610282437 runner_label=ubuntu-24.04); single backend: no other backend tried

Skills: superpowers/using-superpowers,writing-plans,test-driven-development,systematic-debugging,verification-before-completion; BeautifulRust/rust-best-practices

## Next slice

**Gap 2 first-metal landing, else the next pin re-gate of the blocked rows.** Trigger (Gap
2): the parent registers any of steel/bronze/refined_glowstone/refined_obsidian (ingot
declaration + `c:ingots/<metal>` tag) in its delivered zip. Then, in a two-delivered-zips
game, give 3 of that ingot and 2 sticks into the crafting grid and assert the parsed result
slot (`item` = the metal pickaxe, `count` 1, `max_damage`/`durability_left` 500/375/384/4096),
take it and read inventory counts ingots 0 / sticks 0 / pickaxe 1; a gapped 2-ingot control
stays `null`; the steel paxel crafts 1000 in the same run; SELFTEST inversion `EXIT:1`.
Otherwise re-gate the blocked rows at the then-current pin - shield plate
(`blocked(no shield plate texture route ...)`), shield pose
(`blocked(held_use_pose shield flag ...)`), Gap 2 x4 and the EMI alias row -
implement-or-stay-blocked per symbol, no re-proof legs unless a surface changed. The
concrete shield assertion when the plate ever becomes expressible: hold the steel shield
raised in the default `--offscreen` leg, capture the frame, assert the raised steel
held-item region differs from the vanilla raised frame in the plate texture region (parsed
pixel diff), read-open the frame, and keep the `SELFTEST=1` inversion (`EXIT:1`) expecting
the lowered frame.
