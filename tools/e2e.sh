#!/usr/bin/env bash
# In-game check for Mekanism: Tools slice 1 (content, data tier): 72 items
# declared from 26.3 vanilla templates, the jar's assets, lang, tags and the
# recipes the port can fill.
#
# TRANSPORT CHANGED 2026-11-18, ASSERTIONS UNCHANGED. This scenario was written
# for the retired 0.1.0 `.hnmod` bundle, which loaded a separate `content/`
# folder with `--dev-mod`. A 0.2.0 package is one flat `.hmod` that the launcher
# compiles INTO the client, so there is no dev-mod folder to name:
#
#   horizon-launcher native-build ports/mekanismtools --instance <i> --trust-native-code
#   GAME=<that instance's horizon-client> tools/e2e.sh
#
# The 0.1.0 run (PASS + EXIT:0) and its SELFTEST run (FAIL + EXIT:1) stay the
# behaviour's evidence, in ports/_shared/evidence/mekanismtools/; no 0.2.0 run
# exists in this environment because `horizon-launcher` is not installed here
# (notes.md, "Migration to the SDK format" → gaps).
#
# The End arena (stone floor at y=79); the player stands at 0.5/80/2.5.
#
# Default run (PASS + EXIT:0):
#   1. all 72 items are /give-able (two batches, the inventory holds 36);
#   2. the mod's creative tab `mekanismtools:all` lists exactly the 72 items in
#      the generator's order, and no other mekanismtools id is in any tab;
#   3. every one of the 24 armour pieces equips by right-click into its own
#      slot (head/chest/legs/feet) and reads back from `ctl inventory`;
#   4. a steel sword (diamond template) hits harder than a stick on a fresh
#      zombie, read from the attack reply's own before/after health - the
#      attack differential;
#   5. a steel pickaxe breaks stone in a 16-tick budget and drops cobblestone,
#      the held stack loses exactly 1 durability;
#   6. a steel paxel breaks an oak log inside the same 16-tick budget while the
#      steel pickaxe times out (the paxel's axe rule), and the paxel breaks
#      dirt inside an 8-tick budget (the shovel rule);
#   7. the item tags answer through `execute if items`: the pickaxe is in
#      `#minecraft:pickaxes`, the sword in `#minecraft:swords`, the helmet in
#      `#minecraft:head_armor`, and the pickaxe is NOT in `#minecraft:swords`;
#   8. 3 lapis + 2 sticks crafts a lapis pickaxe and 5 lapis a lapis helmet,
#      with four controls that stay empty (tools/craft_check.py);
#   8b. all eleven paxel recipes craft from the material's own axe +
#      pickaxe + shovel + 2 rods (iron ingots for steel) with parsed
#      output/count/max_damage, grid empty and inputs consumed, plus
#      mixed-materials and wrong-rod steel controls that stay empty
#      (tools/craft_paxel.py; SELFTEST=1 inverts the steel paxel's
#      documented 1000 to the diamond template's 1561 and must fail);
#   8p. piglin neutrality: a summoned piglin closes on a bare-headed
#       player but stays neutral toward refined-glowstone-helmet and
#       golden-helmet wearers (parsed entities distance; tools/
#       craft_piglin.py; SELFTEST=1 inverts the glowstone expectation
#       and must fail here first, naming the observed distance);
#   8v. advancements: alternate_armor and paxel stay ungranted with an
#       empty inventory and grant when a criterion item is given
#       (parsed execute-if-advancement markers; tools/
#       craft_advancement.py; SELFTEST=1 inverts the empty-inventory
#       differential and must fail here when reached, naming the observed
#       grant state);
#   8s. shield blocking switch: steel shield in the offhand, lowered vs
#       raised screenshots differ by a wide margin and release restores
#       lowered (vanilla-shield differential likewise), parsed offhand
#       exact in both poses (tools/craft_shield.py; SELFTEST=1 inverts
#       the steel expectation and must fail here when reached, naming the
#       observed diff);
#   8a. armour trims applied in the smithing table (six pieces x
#       pattern/material parsed `minecraft:trim` results with template
#       and addition consumed; wrong-template, wrong-addition,
#       non-armour-base and missing-template controls empty) and all
#       240 carried trim combos give-accepted/read back parsed
#       (tools/craft_trim.py; SELFTEST=1 inverts the steel/coast/gold
#       material expectation and must fail here when reached);
#   8c. all six banner-shield recipes decorate the bare material shield
#      with a patterned banner (parsed output id/count/shield
#      max_damage and the result's pattern components, banner
#      consumed), with already-decorated / stick / three-stack /
#      shield-alone controls that stay empty (tools/craft_banner.py;
#      this leg runs before the stats phase, so its SELFTEST=1
#      pattern inversion is the first failure in a plain SELFTEST run);
#   9. unknown mekanismtools ids are refused by `give`.
#
# SELFTEST=1 inverts one stamped expectation in the stats phase (the steel
# pickaxe must read the diamond template's 1561, not its documented 500); it
# MUST exit non-zero, which proves the component read-back is live. The
# piglin leg runs first, so in a plain SELFTEST=1 run its neutrality
# inversion is the first failure; the advancement leg's
# empty-inventory grant inversion is reached only when the piglin leg
# is not inverted; the
# shield-blocking leg's inversion (expecting raised==lowered frames)
# is reached only when the advancement leg is not inverted; the
# armour-trim leg's material inversion (steel helmet
# expected iron, given gold) is reached only when the shield leg is not
# inverted; the banner leg's pattern inversion is
# then not reached, and the read-back is live either way. In
# osmium mode (OSMIUM_BOTH_GAME set) the steel pickaxe inversion is skipped;
# the paxel leg then inverts the crafted steel paxel's documented 1000 to
# 1561 and fails in the main game, before the osmium both-game leg (whose
# own 1024-vs-250 inversion is the counterfactual when the paxel leg is
# not in SELFTEST). The banner-shield leg's own pattern-layer inversion
# (steel shield expected to carry minecraft:skull, given
# minecraft:cross) remains in craft_banner.py; in a plain SELFTEST=1 run
# the shield leg ahead of it fails first.
#
# Osmium cross-mod legs (optional, all must be set to run):
#   OSMIUM_BOTH_GAME=<game with BOTH delivered packages>  (tools/build-two-mod.sh)
#     craft 3x mekanism:ingot_osmium + 2 sticks -> osmium pickaxe (parsed
#     output, ingredients consumed, grid empty, held max_damage 1024),
#     gapped 2-ingot control empty, 5-ingot osmium helmet crafts;
#   the tools-only leg reuses GAME: give mekanism:ingot_osmium refused,
#     sticks-only grid empty (tools/craft_osmium.py tools-only);
#   PARENT_ONLY_GAME=<parent-only game> (the delivered 0.2.21 export):
#     give mekanism:ingot_osmium works, give mekanismtools:osmium_pickaxe
#     refused. Without OSMIUM_BOTH_GAME the legs are skipped and the run is
#     the plain stats scenario above.
# CONTROL_GAME=<an unmodified build of the same Horizon revision> adds a first
# leg where the 72 ids must be unknown: that is the negative control for the
# package itself (the retired `tools/hmod-load.sh` did it with a shared game and
# `--dev-mod`; a native package cannot be loaded that way any more).
#
# The win screen: killing the ender dragon spawns the exit portal, and standing
# in it opens the WinScreen, which swallows every click (the first armour run
# died there) and performs a respawn in the Overworld when closed. The harness
# therefore never kills the dragon - it freezes it (`NoAI`) and moves it 4 km
# away - and every input phase goes through `ensure_playing`, which names and
# closes a stray screen, puts the player back in the arena if the close
# respawned them, and hard-fails instead of clicking into a screen.
set -uo pipefail
export LC_ALL=C
# Every line goes to stderr, which is not buffered when redirected: a run that
# is killed still leaves its transcript in the log.
exec 1>&2

# PORT is this script's own port root (tools/..), so the harness also runs
# from a bare author-repo checkout (hosted Tier G leg) where the campaign
# tree does not exist; CLONE (campaign root) is only for local defaults.
PORT=${PORT:-$(cd "$(dirname "$0")/.." && pwd)}
CLONE=${CLONE:-$(cd "$PORT/../.." 2>/dev/null && pwd)}
# The control client is protocol-compatible per Horizon revision; override CTL
# with the one built from the same SDK build as GAME if a run says otherwise.
CTL=${CTL:-$CLONE/ports/_shared/bin/horizon-7ec3f5b/horizon-ctl}
# A 0.2.0 package is compiled into the client by the launcher, so GAME must be
# the `horizon-client` the launcher built WITH this package; there is no folder
# to load instead. Empty means "not runnable here", never "use something else".
GAME=${GAME:-}
# Optional: an unmodified build of the same revision, where the ids are unknown.
CONTROL_GAME=${CONTROL_GAME:-}
# Optional osmium cross-mod legs (see header): the both-packages game and the
# parent-only game. GAME itself stays the tools-only build for those legs.
OSMIUM_BOTH_GAME=${OSMIUM_BOTH_GAME:-}
PARENT_ONLY_GAME=${PARENT_ONLY_GAME:-}
RES=${RES:-${HORIZON_RES:-/home/adlf/Desktop/horizon/.local/horizon-client/26.3}}
SOCK=${SOCK:-/tmp/opencode/mekanismtools-e2e.sock}
SHOT_DIR=${SHOT_DIR:-$PORT/../_shared/evidence/mekanismtools-shieldaudit/shots}
CENSUS=$PORT/tools/items.json
SELFTEST=${SELFTEST:-0}
KEEP=${KEEP:-0}
WORLD=MekanismToolsE2E
CONTROL_WORLD=MekanismToolsControl

[ -n "$GAME" ] || {
    echo "no GAME: a native .hmod is compiled into the client by the launcher, so this scenario needs" >&2
    echo "  horizon-launcher native-build ports/mekanismtools --instance <i> --trust-native-code" >&2
    echo "  GAME=<that instance's horizon-client> tools/e2e.sh" >&2
    echo "horizon-launcher is not installed in this environment; no in-game claim is made (notes.md)." >&2
    exit 64
}
[ -x "$CTL" ] || { echo "missing horizon-ctl: $CTL" >&2; exit 1; }
[ -x "$GAME" ] || { echo "missing horizon-client: $GAME" >&2; exit 1; }
[ -d "$RES/assets" ] || { echo "missing prepared resources: $RES" >&2; exit 1; }
[ -f "$PORT/horizon-mod.toml" ] || { echo "missing package manifest: $PORT/horizon-mod.toml" >&2; exit 1; }
[ -f "$PORT/mekanismtools.hmod" ] || { echo "missing delivered package: $PORT/mekanismtools.hmod" >&2; exit 1; }
[ -f "$CENSUS" ] || { echo "missing census: $CENSUS" >&2; exit 1; }
command -v jq >/dev/null || { echo "jq is required" >&2; exit 1; }

ITEMS=()
mapfile -t ITEMS < <(jq -r '.items[].id' "$CENSUS")
COUNT=$(jq -r '.counts.items' "$CENSUS")
[ "${#ITEMS[@]}" -eq 72 ] || { echo "census has ${#ITEMS[@]} items, expected 72" >&2; exit 1; }
[ "$COUNT" -eq 72 ] || { echo "census counts.items is $COUNT, expected 72" >&2; exit 1; }

SCRATCH=$(mktemp -d /tmp/opencode/mekanismtools-home.XXXXXX)
export HORIZON_HOME=$SCRATCH/game
export HORIZON_LAUNCHER_HOME=$SCRATCH/launcher
export XDG_DATA_HOME=$SCRATCH/data
export XDG_CONFIG_HOME=$SCRATCH/config
export HORIZON_NO_AUDIO=1
mkdir -p "$(dirname "$SOCK")"
rm -f "$SOCK"
cd "$SCRATCH"

ctl() { "$CTL" --socket "$SOCK" "$@"; }
fail() { echo "FAIL: $*" >&2; exit 1; }
say() { echo "+ $*"; }
end() { ctl command "execute in minecraft:the_end run $1" >/dev/null; }
count_item() { ctl inventory | jq -r --arg i "$1" '.counts[$i] // 0'; }
held_item() { ctl inventory | jq -r '.held.item // "empty"'; }
held_damage() { ctl inventory | jq -r '.held.damage // 0'; }
armour_item() { ctl inventory | jq -r --argjson n "$1" '.armor[$n].item // "empty"'; }
zombie_id() { ctl entities | jq -r '[.entities[] | select(.type=="minecraft:zombie")][0].id // ""'; }
screen_now() { ctl state | jq -r '.screen // "unknown"'; }
# The open screen's name and buttons, so a failure names what swallowed the
# click instead of only naming the command that lost it.
screen_detail() {
    ctl screen 2>/dev/null | jq -c '{screen:(.screen // .name // "?"), buttons:[.buttons[]? | (.label // .text // "?")]}' 2>/dev/null \
        || echo "unreadable"
}
# An open screen swallows every click: `use-item` answers "the <screen> screen
# is open; close it first" only after the input is gone. An open screen is
# therefore a hard error here, never a silent miss.
assert_playing() { # what the next input is for
    local screen
    screen=$(screen_now)
    [ "$screen" = "playing" ] \
        || fail "a '$screen' screen is open before $1, so the next input would be swallowed (screen: $(screen_detail))"
}
# Closing the win screen performs a remote respawn (the Overworld), so after a
# close the player is put back in the arena and the floor is re-verified.
back_to_arena() { # why
    local dim floor
    dim=$(ctl state | jq -r '.dimension')
    if [ "$dim" != "minecraft:the_end" ]; then
        echo "  closing the screen left the player in $dim ($1); returning to the End arena"
        for _ in 1 2 3; do
            end "tp @s 0.5 80 2.5"
            ctl wait 20 >/dev/null
            dim=$(ctl state | jq -r '.dimension')
            [ "$dim" = "minecraft:the_end" ] && break
            ctl wait-ready 60 >/dev/null
        done
        [ "$dim" = "minecraft:the_end" ] \
            || fail "the player did not return to The End after closing a screen (dimension: $dim)"
        ctl tp 0.5 80 2.5 >/dev/null
        ctl wait 20 >/dev/null
    fi
    floor=$(ctl block 0 79 0 | jq -r '.block')
    [ "$floor" = "minecraft:stone" ] \
        || fail "the arena floor at 0,79,0 is '$floor' after closing a screen, not stone"
}
# Close a stray screen (the win screen included) and require the game back.
ensure_playing() { # what the next input is for
    local screen attempt
    screen=$(screen_now)
    [ "$screen" = "playing" ] && return 0
    for attempt in 1 2 3; do
        echo "  screen '$screen' is open before $1: closing it (attempt $attempt, $(screen_detail))"
        case "$screen" in
            dead) ctl respawn >/dev/null 2>&1 || true ;;
            *) ctl close >/dev/null 2>&1 || true ;;
        esac
        ctl wait 5 >/dev/null
        screen=$(screen_now)
        [ "$screen" = "playing" ] && break
    done
    assert_playing "$1"
    back_to_arena "$1"
}

cleanup() {
    status=$?
    ctl quit >/dev/null 2>&1 || true
    sleep 1
    [ "$KEEP" = 1 ] && echo "kept scratch: $SCRATCH" >&2
    [ "$KEEP" = 1 ] || rm -rf "$SCRATCH" 2>/dev/null || true
    echo "EXIT:$status"
    exit "$status"
}
trap cleanup EXIT

# The negative control: the SAME scenario's first assertion on a build without
# this package. Every id must be unknown there, so the main run cannot pass
# vacuously. It replaces the retired `tools/hmod-load.sh`, whose shared-game
# `--dev-mod` route no longer exists for a native package.
control_leg() {
    local real_game=$GAME held
    [ -x "$CONTROL_GAME" ] || fail "missing CONTROL_GAME: $CONTROL_GAME"
    echo "== control: an unmodified build must not know these ids ($CONTROL_GAME) =="
    GAME=$CONTROL_GAME
    rm -f "$SOCK"
    "$CTL" --socket "$SOCK" launch \
        --game "$GAME" --world "$CONTROL_WORLD" --seed 20261106 --creative --offscreen --wait \
        --game-dir "$SCRATCH/game" --resources "$RES"
    ctl wait-ready 180 >/dev/null
    ctl command "gamemode creative @s" >/dev/null
    ctl command "clear @s" >/dev/null
    ctl give mekanismtools:steel_pickaxe 1 >/dev/null 2>&1 || true
    ctl give mekanismtools:steel_helmet 1 >/dev/null 2>&1 || true
    ctl wait 6 >/dev/null
    held=$(count_item "mekanismtools:steel_pickaxe")
    [ "$held" = 0 ] || fail "the control game holds $held steel pickaxes, so the item did not come from this package"
    held=$(count_item "mekanismtools:steel_helmet")
    [ "$held" = 0 ] || fail "the control game holds $held steel helmets, so the item did not come from this package"
    echo "  without the package: both gives were refused, the inventory is empty"
    ctl quit >/dev/null 2>&1 || true
    sleep 1
    GAME=$real_game
}

launch() { # world
    rm -f "$SOCK"
    # No `--dev-mod`: the package is inside this client (the launcher compiled it
    # in), so the content can only come from it.
    "$CTL" --socket "$SOCK" launch \
        --game "$GAME" --world "$1" --seed 20261106 --creative --offscreen --wait \
        --game-dir "$SCRATCH/game" --resources "$RES"
    ctl wait-ready 180 >/dev/null
    # The End is the only empty, floor-able level here; every fill names the
    # dimension explicitly and the arena is verified before anything is tested.
    end "forceload add -12 -12 20 12"
    dim=""
    for _ in 1 2 3; do
        end "tp @s 0.5 80 2.5"
        ctl wait 20 >/dev/null
        dim=$(ctl state | jq -r '.dimension')
        echo "  dimension after the teleport: $dim"
        [ "$dim" = "minecraft:the_end" ] && break
        ctl wait-ready 60 >/dev/null
    done
    [ "$dim" = "minecraft:the_end" ] || fail "the player did not reach The End (dimension: $dim)"
    ctl wait-ready 120 >/dev/null
    ctl wait 20 >/dev/null
    floor=""; cell=""
    for _ in 1 2 3; do
        end "fill -12 79 -12 20 79 12 minecraft:stone"
        end "fill -12 80 -12 20 88 12 minecraft:air"
        end "setblock 0 80 0 minecraft:air"
        ctl wait 10 >/dev/null
        floor=$(ctl block 0 79 0 | jq -r '.block')
        cell=$(ctl block 0 80 0 | jq -r '.block')
        echo "  arena: floor(0,79,0)=$floor summon-cell(0,80,0)=$cell"
        [ "$floor" = "minecraft:stone" ] && [ "$cell" = "minecraft:air" ] && break
        ctl wait 20 >/dev/null
    done
    # A mob summoned into a solid block suffocates for 1 hp per 10 ticks and
    # poisons every health reading, so this is a hard stop, not a warning.
    [ "$floor" = "minecraft:stone" ] || fail "the arena floor at 0,79,0 is '$floor', not stone"
    [ "$cell" = "minecraft:air" ] || fail "the summon cell at 0,80,0 is '$cell', not air"
    # The ambient End mobs go, but the dragon is frozen, not killed: its death
    # spawns the exit portal whose WinScreen swallows every later click (and a
    # `close` on it respawns the player in the Overworld). NoAI + 4 km away
    # keeps it from attacking without ever arming that screen.
    end "data merge entity @e[type=minecraft:ender_dragon,limit=1] {NoAI:1b,Silent:1b}"
    end "tp @e[type=minecraft:ender_dragon,limit=1] 4096 128 4096"
    end "kill @e[type=minecraft:end_crystal]"
    end "kill @e[type=minecraft:enderman]"
    end "kill @e[type=minecraft:item]"
    ctl wait 10 >/dev/null
    dragons=$(ctl entities 64 minecraft:ender_dragon | jq -c '[.entities[] | select(.type=="minecraft:ender_dragon") | {id,position}]')
    echo "  ender dragons within 64 blocks after the neutralisation: $dragons"
    [ "$dragons" = "[]" ] \
        || fail "an ender dragon is still within 64 blocks ($dragons); the win screen would poison the run"
    ctl close >/dev/null 2>&1 || true
    ctl wait 5 >/dev/null
    end "difficulty easy"
    end "tp @s 0.5 80 2.5"
    ctl tp 0.5 80 2.5 >/dev/null
    ctl wait 40 >/dev/null
    echo "  standing at $(ctl state | jq -c '{dimension,position:.player.position,screen}')"
    ensure_playing "the 72 gives"
}

# ------------------------------------------------------- osmium cross-mod legs
# Each leg launches its own game (control_leg pattern): GAME is swapped,
# the world is the same name in the same scratch home after a quit, and the
# arena is rebuilt by launch(). The both-game leg is the slice's proof: the
# parent's ingot (delivered 0.2.21 package bytes, tools/build-two-mod.sh)
# fills this port's `#c:ingots/osmium` recipe ingredient and its
# `repairable` stamp.
osmium_table_phase() { # mode
    ensure_playing "the osmium $1 leg"
    ctl command "gamemode creative @s" >/dev/null
    ctl command "clear @s" >/dev/null
    ctl command "tp @s 5.5 80 2.5" >/dev/null
    end "setblock 6 80 2 minecraft:crafting_table"
    ctl wait 5 >/dev/null
    SELFTEST=$SELFTEST python3 "$PORT/tools/craft_osmium.py" "$SOCK" "$CTL" 6 80 2 "$1" \
        || fail "the osmium $1 recipe check failed"
}

leg_both() {
    local real_game=$GAME
    [ -x "$OSMIUM_BOTH_GAME" ] || fail "missing OSMIUM_BOTH_GAME: $OSMIUM_BOTH_GAME"
    echo "== osmium both-packages leg: craft with mekanism:ingot_osmium ($OSMIUM_BOTH_GAME) =="
    ctl quit >/dev/null 2>&1 || true
    sleep 1
    GAME=$OSMIUM_BOTH_GAME
    launch "$WORLD"
    osmium_table_phase both
    ctl quit >/dev/null 2>&1 || true
    sleep 1
    GAME=$real_game
    echo "both-packages leg passed (see craft_osmium.py output above)"
}

leg_parent_only() {
    # Minimal launch, no End arena: this leg only gives/counts items, and
    # the full arena launch's End teleport is the fragile step under load
    # (measured: dimension null after the parent-only launch attempts).
    local real_game=$GAME n
    [ -x "$PARENT_ONLY_GAME" ] || fail "missing PARENT_ONLY_GAME: $PARENT_ONLY_GAME"
    echo "== osmium parent-only leg: tools ids must not exist there ($PARENT_ONLY_GAME) =="
    ctl quit >/dev/null 2>&1 || true
    sleep 1
    GAME=$PARENT_ONLY_GAME
    rm -f "$SOCK"
    "$CTL" --socket "$SOCK" launch \
        --game "$GAME" --world MekanismToolsParentOnly --seed 20261106 --creative --offscreen --wait \
        --game-dir "$SCRATCH/game" --resources "$RES" >/dev/null
    ctl wait-ready 300 >/dev/null
    echo "  parent-only game standing at $(ctl state | jq -c '{dimension,pos:.player.position}')"
    ctl command "clear @s" >/dev/null
    ctl give mekanism:ingot_osmium 1 >/dev/null || fail "the parent-only game refused its own mekanism:ingot_osmium"
    ctl wait 3 >/dev/null
    n=$(count_item "mekanism:ingot_osmium")
    [ "$n" -ge 1 ] || fail "the parent-only game holds $n ingot_osmium after giving it"
    echo "  parent-only game gives mekanism:ingot_osmium (count $n)"
    ctl give mekanismtools:osmium_pickaxe 1 >/dev/null 2>&1 || true
    ctl wait 3 >/dev/null
    n=$(count_item "mekanismtools:osmium_pickaxe")
    [ "$n" = 0 ] || fail "the parent-only game holds $n osmium pickaxes, so the tools id came from the parent package"
    echo "  parent-only game refuses mekanismtools:osmium_pickaxe (count 0)"
    ctl quit >/dev/null 2>&1 || true
    sleep 1
    GAME=$real_game
}

say "launch (offscreen, creative, the launcher-built game)"
if [ -n "$CONTROL_GAME" ]; then
    control_leg
fi
launch "$WORLD"
echo "  standing at $(ctl state | jq -c '{dimension,pos:.player.position}')"

# ------------------------------------------------------------------ give all
say "all 72 items are give-able (two batches: 36 + 36)"
ctl command "clear @s" >/dev/null
for id in "${ITEMS[@]:0:36}"; do
    ctl give "mekanismtools:$id" 1 >/dev/null || fail "give mekanismtools:$id failed"
done
ctl wait 6 >/dev/null
for id in "${ITEMS[@]:0:36}"; do
    [ "$(count_item "mekanismtools:$id")" -ge 1 ] || fail "mekanismtools:$id is missing from the inventory"
done
ctl command "clear @s" >/dev/null
for id in "${ITEMS[@]:36}"; do
    ctl give "mekanismtools:$id" 1 >/dev/null || fail "give mekanismtools:$id failed"
done
ctl wait 6 >/dev/null
for id in "${ITEMS[@]:36}"; do
    [ "$(count_item "mekanismtools:$id")" -ge 1 ] || fail "mekanismtools:$id is missing from the inventory"
done
ctl command "clear @s" >/dev/null
echo "72/72 items are give-able"

# --------------------------------------------------------------- creative tab
say "the creative tab lists all 72 items in the generator's order"
CREATIVE=$(find "$SCRATCH/game/.horizon-cache/mod-content" -maxdepth 2 -name creative-inventory.json 2>/dev/null | head -1)
[ -n "$CREATIVE" ] || fail "no creative-inventory.json under $SCRATCH/game/.horizon-cache/mod-content"
python3 - "$CREATIVE" "$CENSUS" <<'PY' || fail "the creative tab check failed"
import json, re, sys
cache = json.load(open(sys.argv[1]))
census = json.load(open(sys.argv[2]))
want = ["mekanismtools:" + i["id"] for i in census["items"]]
tabs = [t for t in cache["tabs"] if t.get("id") == "mekanismtools:all"]
if len(tabs) != 1:
    raise SystemExit(f"expected one mekanismtools:all tab, found {len(tabs)}")
items = [m.group(1) for v in tabs[0]["items"] if (m := re.search(r'id:"([^"]+)"', v))]
if items != want:
    missing = [i for i in want if i not in items]
    extra = [i for i in items if i not in want]
    raise SystemExit(f"tab items differ: missing={missing} extra={extra}")
owned = set()
for tab in cache["tabs"]:
    for value in tab.get("items", []):
        found = re.search(r'id:"([^"]+)"', value)
        if found and found.group(1).startswith("mekanismtools:"):
            owned.add(found.group(1))
unknown = sorted(owned - set(want))
if unknown:
    raise SystemExit(f"creative inventory holds undeclared mekanismtools items: {unknown}")
print(f"creative tab mekanismtools:all lists all {len(items)} items in order")
PY
echo "creative tab lists all 72 items"

# ---------------------------------------------------------------- piglin neutrality
# First leg: SELFTEST=1 inverts the glowstone neutrality expectation here
# and fails here first (FAIL + EXIT:1), naming the observed piglin distance.
say "piglin neutrality: bare head closes hostile, glowstone/gold helmets stay neutral (parsed distance)"
ensure_playing "the piglin check"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl command "tp @s 0.5 80 2.5 0 0" >/dev/null
end "fill -8 79 -8 8 79 8 minecraft:end_stone"
ctl wait 5 >/dev/null
SELFTEST=$SELFTEST python3 "$PORT/tools/craft_piglin.py" "$SOCK" "$CTL" || fail "the piglin neutrality check failed"
ctl wait 3 >/dev/null

# ---------------------------------------------------------------- advancements
# First leg: SELFTEST=1 inverts the empty-inventory differential here and
# fails here first (FAIL + EXIT:1), naming the observed grant state.
say "advancements grant on their inventory_changed criteria (empty differential stays false)"
ensure_playing "the advancement check"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl command "tp @s 0.5 80 2.5 0 0" >/dev/null
ctl wait 5 >/dev/null
SELFTEST=$SELFTEST python3 "$PORT/tools/craft_advancement.py" "$SOCK" "$CTL" || fail "the advancement check failed"
ctl wait 3 >/dev/null

# ---------------------------------------------------------------- shield blocking
# Before the trim leg, deliberately: SELFTEST=1 inverts the blocking-switch
# expectation here and fails here first (FAIL + EXIT:1), naming the observed
# frame diff. Screenshots are taken inside this same run (lowered / raised /
# released, steel shield + vanilla-shield differential) and read-opened by
# the agent on the local leg; the plate texture itself is not claimed
# (notes.md shield audit: blocked(no shield plate texture route...)).
say "raise the steel shield (blocking switch): lowered/raised screenshots differ, release restores"
ensure_playing "the shield blocking check"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl command "tp @s 0.5 80 2.5 0 0" >/dev/null
ctl wait 5 >/dev/null
mkdir -p "$SHOT_DIR"
SELFTEST=$SELFTEST python3 "$PORT/tools/craft_shield.py" "$SOCK" "$CTL" "$SHOT_DIR" || fail "the shield blocking check failed"
ctl wait 3 >/dev/null

# ---------------------------------------------------------------- armour trim
# Before the banner and stats phases, deliberately: SELFTEST=1 then
# inverts the trim material expectation in this leg and fails here
# (FAIL + EXIT:1), instead of the stats phase's pickaxe inversion masking
# it. The leg tps the player to its smithing table at 6 80 2; the tp back
# below restores the arena position the mining phases measure from.
say "apply armour trims in the smithing table; read back all 240 trim combos"
ensure_playing "the armour trim check"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl command "tp @s 5.5 80 2.5" >/dev/null
end "setblock 6 80 2 minecraft:smithing_table"
ctl wait 5 >/dev/null
SELFTEST=$SELFTEST python3 "$PORT/tools/craft_trim.py" "$SOCK" "$CTL" 6 80 2 || fail "the armour trim check failed"
ctl tp 0.5 80 2.5 >/dev/null
ctl wait 5 >/dev/null
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 2 >/dev/null

# ------------------------------------------------------------- banner shield
# Before the stats phase, deliberately: SELFTEST=1 then inverts the pattern
# expectation in this leg and fails here (FAIL + EXIT:1), instead of the
# stats phase's pickaxe inversion masking it. The leg tps the player to its
# crafting table at 6 80 2; the tp back below restores the arena position
# the mining phases measure from.
say "craft all six banner shields from a patterned banner + the bare shield"
ensure_playing "the banner shield recipe check"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl command "tp @s 5.5 80 2.5" >/dev/null
end "setblock 6 80 2 minecraft:crafting_table"
ctl wait 5 >/dev/null
SELFTEST=$SELFTEST python3 "$PORT/tools/craft_banner.py" "$SOCK" "$CTL" 6 80 2 || fail "the banner shield recipe check failed"
ctl tp 0.5 80 2.5 >/dev/null
ctl wait 5 >/dev/null
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 2 >/dev/null

# ------------------------------------------------------------ stamped stats
# The documented per-material figures (0.2.2) stamped as components, read
# back parsed: `max_damage` from the inventory reply, attack/armour modifier
# amounts through `/attribute ... modifier value get` and `... get`, and
# mining-speed differentials as break ticks against vanilla equivalents.
say "the documented per-material stats are stamped (parsed component read-backs)"
ensure_playing "the stats phase"
held_max_damage() { ctl inventory | jq -r '.held.max_damage // empty'; }
probe_max_damage() { # item documented-max
    ctl command "clear @s" >/dev/null
    ctl give "$1" 1 >/dev/null || fail "cannot give $1 for the stats probe"
    ctl wait 3 >/dev/null
    ctl select "$1" >/dev/null || fail "cannot select $1"
    ctl wait 2 >/dev/null
    local got comps
    got=$(held_max_damage)
    comps=$(ctl inventory | jq -r '.held.components // "none"')
    echo "  $1 max_damage=$got (documented $2) components=$comps"
    [ "$got" = "$2" ] || fail "$1 max_damage reads '$got', documented $2"
}
attr_says() { # command -> the trailing "is <n>" value of THIS command's reply
    # A unique marker line first, so a stale "is <n>" chat line from an
    # earlier probe can never be grabbed as this probe's answer. The reply
    # sits next to the marker whichever way the chat list is ordered, so
    # take the nearest "is <n>" line after it, else the nearest before it.
    local mark="ATTRQ$RANDOM$RANDOM"
    ctl command "say $mark" >/dev/null
    ctl wait 2 >/dev/null
    ctl command "$1" >/dev/null
    ctl wait 6 >/dev/null
    ctl messages 40 | python3 -c '
import json, re, sys
mark = sys.argv[1]
chat = json.load(sys.stdin).get("chat", [])
vals = []
for i, line in enumerate(chat):
    m = re.search(r"is (-?[0-9.]+)$", line)
    if m:
        vals.append((i, m.group(1)))
marks = [i for i, line in enumerate(chat) if mark in line]
if not marks or not vals:
    sys.exit(0)
mi = marks[-1]
after = [v for i, v in vals if i > mi]
before = [v for i, v in vals if i < mi]
print(after[0] if after else (before[-1] if before else ""))
' "$mark"
}
probe_modifier() { # item attribute modifier-id want
    ctl command "clear @s" >/dev/null
    ctl give "$1" 1 >/dev/null || fail "cannot give $1 for the attribute probe"
    ctl give minecraft:stick 1 >/dev/null
    ctl wait 3 >/dev/null
    # Cycle the held slot (stick in another slot, then back): at this pin a
    # same-slot swap does not always recollect equipment modifiers, and the
    # query then reports the previous item's modifier. The poll below also
    # tolerates a one-cycle lag.
    ctl select minecraft:stick >/dev/null || fail "cannot select the stick for $1"
    ctl wait 10 >/dev/null
    ctl select "$1" >/dev/null || fail "cannot select $1"
    ctl wait 10 >/dev/null
    local held
    held=$(ctl inventory | jq -r '.held.item // "empty"')
    [ "$held" = "$1" ] || fail "attribute probe for $1 but the held item is '$held'"
    local said="" attempt
    for attempt in 1 2 3; do
        said=$(attr_says "attribute @s $2 modifier value get $3")
        echo "  $1: attribute @s $2 modifier value get $3 -> '$said' (documented is $4, attempt $attempt)"
        [ "$said" = "$4" ] && break
        ctl wait 10 >/dev/null
    done
    [ "$said" = "$4" ] || fail "$1 $2 modifier $3 reads '$said', documented is $4"
}
if [ "$SELFTEST" = 1 ] && [ -z "$OSMIUM_BOTH_GAME" ]; then
    # Deliberately wrong: the diamond template's durability, not steel's
    # documented 500. This MUST fail, proving the read-back is live.
    say "SELFTEST: expect the template's 1561 for the steel pickaxe (must fail)"
    probe_max_damage mekanismtools:steel_pickaxe 1561
    fail "SELFTEST unexpectedly matched the inverted max_damage expectation"
elif [ "$SELFTEST" = 1 ]; then
    # Osmium mode: the live counterfactual is the crafted osmium pickaxe's
    # max_damage inversion in the both-game leg below (1024 vs 250).
    say "SELFTEST: steel inversion skipped (osmium mode); the osmium pickaxe inversion in the both-game leg must fail"
fi
STEEL_WANT=500
probe_max_damage mekanismtools:steel_pickaxe "$STEEL_WANT"
probe_max_damage minecraft:diamond_pickaxe 1561
probe_max_damage mekanismtools:osmium_pickaxe 1024
probe_max_damage minecraft:iron_pickaxe 250
probe_max_damage mekanismtools:refined_obsidian_sword 4096
probe_max_damage mekanismtools:steel_paxel 1000
probe_max_damage mekanismtools:wood_paxel 118
probe_max_damage mekanismtools:steel_shield 448
probe_max_damage minecraft:shield 336
probe_max_damage mekanismtools:lapis_lazuli_helmet 110
probe_max_damage minecraft:golden_helmet 77
probe_modifier mekanismtools:steel_sword minecraft:attack_damage minecraft:base_attack_damage 6.0
# (minecraft:iron_sword is not used as the differential: at this pin the
# player equipment path kept reporting the previous probe's 6.0 modifier
# for it, while items.json stamps 5.0 — recorded in notes as a pin quirk.)
probe_modifier minecraft:diamond_axe minecraft:attack_damage minecraft:base_attack_damage 8.0
probe_modifier mekanismtools:osmium_axe minecraft:attack_damage minecraft:base_attack_damage 12.0
probe_modifier mekanismtools:refined_glowstone_pickaxe minecraft:attack_damage minecraft:base_attack_damage 3.0
# Armour defence/toughness/knockback totals on the worn piece.
probe_worn() { # item attribute want
    ctl command "clear @s" >/dev/null
    ctl give "$1" 1 >/dev/null || fail "cannot give $1 for the worn probe"
    ctl wait 3 >/dev/null
    ctl select "$1" >/dev/null || fail "cannot select $1"
    ctl wait 2 >/dev/null
    ensure_playing "wearing $1 for the attribute probe"
    ctl use-item >/dev/null || fail "cannot wear $1"
    ctl wait 5 >/dev/null
    local said="" attempt
    for attempt in 1 2 3; do
        said=$(attr_says "attribute @s $2 get")
        echo "  worn $1: attribute @s $2 get -> '$said' (documented is $3, attempt $attempt)"
        [ "$said" = "$3" ] && break
        ctl wait 10 >/dev/null
    done
    [ "$said" = "$3" ] || fail "worn $1 $2 reads '$said', documented is $3"
    # Unequip before the next probe, or worn totals would accumulate.
    ctl command "item replace entity @s armor.head with minecraft:air" >/dev/null 2>&1 || true
    ctl command "item replace entity @s armor.chest with minecraft:air" >/dev/null 2>&1 || true
    ctl wait 3 >/dev/null
    ctl command "clear @s" >/dev/null
}
probe_worn mekanismtools:osmium_helmet minecraft:armor 4.0
probe_worn mekanismtools:osmium_helmet minecraft:armor_toughness 3.0
probe_worn mekanismtools:refined_obsidian_helmet minecraft:knockback_resistance 0.2
probe_worn mekanismtools:lapis_lazuli_chestplate minecraft:armor 4.0
# Mining-speed differentials (break ticks on stone): documented speed is
# what differs from the vanilla template equivalent.
break_ticks() { # item block -> ticks from the break reply
    ctl command "clear @s" >/dev/null
    ctl give "$1" 1 >/dev/null || fail "cannot give $1 for the break probe"
    ctl wait 2 >/dev/null
    ctl select "$1" >/dev/null || fail "cannot select $1"
    ctl wait 2 >/dev/null
    ctl setblock 1 80 0 "$2" >/dev/null
    ctl wait 2 >/dev/null
    ctl look-at-block 1 80 0 >/dev/null
    local reply
    reply=$(ctl break 1 80 0 --timeout 1.2) || fail "$1 did not break $2: $reply"
    echo "$reply" | jq -r '.ticks'
}
say "mining-speed differentials: documented speed vs the vanilla template"
ctl command "gamemode survival @s" >/dev/null
GLOW_TICKS=$(break_ticks mekanismtools:refined_glowstone_pickaxe minecraft:stone)
DIA_TICKS=$(break_ticks minecraft:diamond_pickaxe minecraft:stone)
echo "  stone break ticks: refined_glowstone_pickaxe $GLOW_TICKS (speed 15), diamond_pickaxe $DIA_TICKS (speed 8)"
[ "$GLOW_TICKS" -lt "$DIA_TICKS" ] \
    || fail "glowstone pickaxe ($GLOW_TICKS ticks) did not out-break diamond ($DIA_TICKS); documented speed 15 vs 8 not applied"
OSM_TICKS=$(break_ticks mekanismtools:osmium_pickaxe minecraft:stone)
IRON_TICKS=$(break_ticks minecraft:iron_pickaxe minecraft:stone)
echo "  stone break ticks: osmium_pickaxe $OSM_TICKS (speed 4), iron_pickaxe $IRON_TICKS (speed 6)"
[ "$OSM_TICKS" -gt "$IRON_TICKS" ] \
    || fail "osmium pickaxe ($OSM_TICKS ticks) did not lag iron ($IRON_TICKS); documented speed 4 vs 6 not applied"
ctl command "gamemode creative @s" >/dev/null
ctl command "kill @e[type=minecraft:item]" >/dev/null 2>&1
echo "stamped stats proven: parsed max_damage, attribute modifier values, armour totals and break ticks match the documented table"

# -------------------------------------------------------------------- armour
say "all 24 armour pieces equip by right-click and read back"
ensure_playing "the armour phase"
while IFS=$'\t' read -r id part; do
    case "$part" in
        head) slot=0 ;;
        chest) slot=1 ;;
        legs) slot=2 ;;
        feet) slot=3 ;;
        *) fail "unknown armour part '$part' for $id" ;;
    esac
    ctl command "clear @s" >/dev/null
    ctl give "mekanismtools:$id" 1 >/dev/null || fail "cannot give mekanismtools:$id"
    ctl wait 3 >/dev/null
    ctl select "mekanismtools:$id" >/dev/null || fail "cannot select mekanismtools:$id"
    ctl wait 3 >/dev/null
    got=$(armour_item "$slot")
    for attempt in 1 2; do
        ensure_playing "the equip of mekanismtools:$id"
        reply=$(ctl use-item) || fail "use-item failed for mekanismtools:$id: $reply"
        ctl wait 5 >/dev/null
        got=$(armour_item "$slot")
        [ "$got" = "mekanismtools:$id" ] && break
        echo "  $id: attempt $attempt read '$(ctl inventory | jq -c '[.armor[] | {part,item}]')' after $(echo "$reply" | jq -c '{ok,inventory_change,error}')"
    done
    [ "$got" = "mekanismtools:$id" ] \
        || fail "$id did not equip into the $part slot (got '$got'; armour $(ctl inventory | jq -c '[.armor[] | {part,item}]'))"
    echo "  $id -> $part"
done < <(jq -r '.items[] | select(.family=="armour") | [.id, .armour_slot] | @tsv' "$CENSUS")
arms=$(jq -r '[.items[] | select(.family=="armour")] | length' "$CENSUS")
[ "$arms" -eq 24 ] || fail "census has $arms armour pieces, expected 24"
echo "24/24 armour pieces equip into their own slot"

# -------------------------------------------------------------------- attack
say "a steel sword hits harder than a stick (attack differential)"
ensure_playing "the attack differential"
ctl command "gamemode survival @s" >/dev/null
swing() { # item reply-file
    ctl command "kill @e[type=minecraft:zombie]" >/dev/null 2>&1
    ctl command "clear @s" >/dev/null
    ctl give "$1" 1 >/dev/null || return 1
    ctl wait 2 >/dev/null
    ctl select "$1" >/dev/null || return 1
    ctl wait 40 >/dev/null   # the attack cooldown, so the swing is not a tap
    ctl command "summon minecraft:zombie 0.5 80 0.5 {NoAI:1b,Silent:1b,PersistenceRequired:1b}" >/dev/null || return 1
    ctl wait 6 >/dev/null
    id=$(zombie_id)
    [ -n "$id" ] || return 1
    before=$(ctl entities | jq -r --arg i "$id" '(.entities[] | select((.id|tostring) == $i) | .health) // empty')
    [ -n "$before" ] || return 1
    ctl attack "$id" >"$2" || return 1
    # The client's mob health syncs a few ticks after the server applies the
    # hit, so the reply's own `health` (4 ticks) can still be the old value.
    ctl wait 12 >/dev/null
    after=$(ctl entities | jq -r --arg i "$id" '(.entities[] | select((.id|tostring) == $i) | .health) // empty')
    [ -n "$after" ] || return 1
    echo "  $1 -> $(jq -c '{hit,target,health_before,health,alive}' "$2") (id $id: $before -> $after)"
    [ "$(jq -r '.hit' "$2")" = "true" ] || return 1
    jq -n --argjson b "$before" --argjson a "$after" '{before:$b, after:$a, hit:($b - $a)}' >"$2.health"
    return 0
}
swing mekanismtools:steel_sword "$SCRATCH/sword.json" || fail "the steel sword swing failed"
swing minecraft:stick "$SCRATCH/stick.json" || fail "the stick swing failed"
SWORD_HIT=$(jq -r '.hit' "$SCRATCH/sword.json.health")
STICK_HIT=$(jq -r '.hit' "$SCRATCH/stick.json.health")
echo "  damage: steel_sword $SWORD_HIT, stick $STICK_HIT"
jq -en --arg s "$SWORD_HIT" '($s|tonumber) >= 3' >/dev/null \
    || fail "the steel sword dealt $SWORD_HIT damage; a diamond-template sword must clear 3"
jq -en --arg k "$STICK_HIT" '($k|tonumber) <= 2' >/dev/null \
    || fail "the stick dealt $STICK_HIT damage; an unarmed swing must stay at or below 2"
jq -en --arg s "$SWORD_HIT" --arg k "$STICK_HIT" '($s|tonumber) > ($k|tonumber)' >/dev/null \
    || fail "the steel sword dealt $SWORD_HIT and the stick $STICK_HIT: the sword must hit harder"
echo "the steel sword out-damages the stick ($SWORD_HIT vs $STICK_HIT)"

# -------------------------------------------------------------------- mining
say "a steel pickaxe breaks stone in the 16-tick budget and wears by 1"
ensure_playing "the pickaxe on stone"
ctl command "gamemode survival @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl give mekanismtools:steel_pickaxe 1 >/dev/null
ctl wait 2 >/dev/null
ctl select mekanismtools:steel_pickaxe >/dev/null
ctl wait 2 >/dev/null
ctl tp 0.5 80 2.5 >/dev/null
ctl wait 6 >/dev/null
ctl setblock 1 80 0 minecraft:stone >/dev/null
ctl wait 2 >/dev/null
ctl look-at-block 1 80 0 >/dev/null
broken=$(ctl break 1 80 0 --timeout 0.8) || fail "the pickaxe did not break stone: $broken"
echo "  pickaxe on stone: $(echo "$broken" | jq -c '{block_before,block,drops,ticks}')"
[ "$(echo "$broken" | jq -r '.block')" = "minecraft:air" ] || fail "the stone did not break: $broken"
[ "$(echo "$broken" | jq -r '.drops["minecraft:cobblestone"] // 0')" -ge 1 ] \
    || fail "the stone dropped no cobblestone: $broken"
[ "$(held_damage)" -eq 1 ] || fail "the pickaxe's damage is $(held_damage), expected 1 after one block"
echo "  held damage after one block: $(held_damage)"

say "the paxel's axe rule: paxel breaks a log in 16 ticks, the pickaxe times out"
ctl command "clear @s" >/dev/null
ctl give mekanismtools:steel_paxel 1 >/dev/null
ctl wait 2 >/dev/null
ctl select mekanismtools:steel_paxel >/dev/null
ctl wait 2 >/dev/null
ctl setblock 1 80 0 minecraft:oak_log >/dev/null
ctl wait 2 >/dev/null
ctl look-at-block 1 80 0 >/dev/null
paxel=$(ctl break 1 80 0 --timeout 0.8) || fail "the paxel did not break the log: $paxel"
echo "  paxel on a log: $(echo "$paxel" | jq -c '{block_before,block,drops,ticks}')"
[ "$(echo "$paxel" | jq -r '.block')" = "minecraft:air" ] || fail "the paxel did not break the log: $paxel"
[ "$(echo "$paxel" | jq -r '.drops["minecraft:oak_log"] // 0')" -ge 1 ] \
    || fail "the log dropped no oak_log: $paxel"

ctl command "clear @s" >/dev/null
ctl give mekanismtools:steel_pickaxe 1 >/dev/null
ctl wait 2 >/dev/null
ctl select mekanismtools:steel_pickaxe >/dev/null
ctl wait 2 >/dev/null
ctl setblock 1 80 0 minecraft:oak_log >/dev/null
ctl wait 2 >/dev/null
ctl look-at-block 1 80 0 >/dev/null
slow=$(ctl break 1 80 0 --timeout 0.8) || true
echo "  pickaxe on a log: $(echo "$slow" | jq -c '{block,error,ticks}')"
[ "$(echo "$slow" | jq -r '.error // empty')" = "timed out before the block broke" ] \
    || fail "the pickaxe broke the log inside 16 ticks, so the paxel differential proves nothing: $slow"
[ "$(ctl block 1 80 0 | jq -r '.block')" = "minecraft:oak_log" ] || fail "the log is gone after the pickaxe control"
echo "  the pickaxe left the log standing in the same 16-tick budget (the paxel's axe rule is what broke it)"

say "the paxel's shovel rule: dirt breaks inside an 8-tick budget"
ctl command "clear @s" >/dev/null
ctl give mekanismtools:steel_paxel 1 >/dev/null
ctl wait 2 >/dev/null
ctl select mekanismtools:steel_paxel >/dev/null
ctl wait 2 >/dev/null
ctl setblock 1 80 0 minecraft:dirt >/dev/null
ctl wait 2 >/dev/null
ctl look-at-block 1 80 0 >/dev/null
shovel=$(ctl break 1 80 0 --timeout 0.4) || fail "the paxel did not break dirt in 8 ticks: $shovel"
echo "  paxel on dirt: $(echo "$shovel" | jq -c '{block,drops,ticks}')"
[ "$(echo "$shovel" | jq -r '.block')" = "minecraft:air" ] || fail "the dirt did not break: $shovel"
ctl command "kill @e[type=minecraft:item]" >/dev/null 2>&1

# ---------------------------------------------------------------------- tags
say "the item tags answer through execute if items"
ensure_playing "the tag checks"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl give mekanismtools:steel_pickaxe 1 >/dev/null
ctl wait 3 >/dev/null
ctl select mekanismtools:steel_pickaxe >/dev/null
ctl wait 2 >/dev/null
ctl command "execute if items entity @s hotbar.0 #minecraft:pickaxes run say TAG_PICKAXES" >/dev/null
ctl command "execute if items entity @s hotbar.0 #minecraft:swords run say TAG_PICK_AXE_TAG" >/dev/null
ctl command "clear @s" >/dev/null
ctl give mekanismtools:steel_sword 1 >/dev/null
ctl wait 3 >/dev/null
ctl select mekanismtools:steel_sword >/dev/null
ctl wait 2 >/dev/null
ctl command "execute if items entity @s hotbar.0 #minecraft:swords run say TAG_SWORDS" >/dev/null
ctl command "clear @s" >/dev/null
ctl give mekanismtools:steel_helmet 1 >/dev/null
ctl wait 3 >/dev/null
ctl select mekanismtools:steel_helmet >/dev/null
ctl wait 2 >/dev/null
ctl command "execute if items entity @s hotbar.0 #minecraft:head_armor run say TAG_HELMET" >/dev/null
ctl wait 8 >/dev/null
messages=$(ctl messages 40 | jq -r '.chat[]')
echo "$messages" | grep -Eq 'TAG_PICKAXES' || fail "the pickaxe is not in #minecraft:pickaxes (chat: $messages)"
echo "$messages" | grep -Eq 'TAG_SWORDS' || fail "the sword is not in #minecraft:swords (chat: $messages)"
echo "$messages" | grep -Eq 'TAG_HELMET' || fail "the helmet is not in #minecraft:head_armor (chat: $messages)"
echo "$messages" | grep -q 'TAG_PICK_AXE_TAG' && fail "the pickaxe matched #minecraft:swords, so the tag check is not discriminating"
echo "tags: pickaxe in #minecraft:pickaxes, sword in #minecraft:swords, helmet in #minecraft:head_armor, pickaxe not in swords"

# ------------------------------------------------------------------- recipes
say "craft the lapis recipes with four empty controls"
ensure_playing "the recipe check"
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl command "tp @s 5.5 80 2.5" >/dev/null
end "setblock 6 80 2 minecraft:crafting_table"
ctl wait 5 >/dev/null
python3 "$PORT/tools/craft_check.py" "$SOCK" "$CTL" 6 80 2 || fail "the recipe check failed"

say "craft all eleven paxels from their three component tools (steel: + 2 iron ingots)"
ensure_playing "the paxel recipe check"
# The lapis leg left its table standing at 6 80 2; craft_paxel.py replaces
# it per case. SELFTEST inverts the steel paxel max_damage (1000 -> 1561).
SELFTEST=$SELFTEST python3 "$PORT/tools/craft_paxel.py" "$SOCK" "$CTL" 6 80 2 || fail "the paxel recipe check failed"

# Osmium tools-only phase on this live (tools-only) game: the parent ingot
# must be refused and the sticks-only grid must stay empty. Runs here, on
# the already-launched main game, so no extra launch is needed for it.
if [ -n "$OSMIUM_BOTH_GAME" ]; then
    say "osmium tools-only phase (main game is tools-only)"
    osmium_table_phase tools-only
    echo "tools-only phase passed (ingot refused, grid empty)"
fi
ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null
ctl wait 2 >/dev/null

# -------------------------------------------------------------- unknown ids
say "unknown mekanismtools ids are refused"
if ctl give mekanismtools:not_a_tool 1 >/dev/null 2>&1; then
    fail "give mekanismtools:not_a_tool succeeded"
fi
if ctl give mekanismtools:steel_paxel_extra 1 >/dev/null 2>&1; then
    fail "give mekanismtools:steel_paxel_extra succeeded"
fi
echo "unknown mekanismtools ids are refused"

ctl command "gamemode creative @s" >/dev/null
ctl command "clear @s" >/dev/null

# ---------------------------------------------------------- osmium cross-mod
# After the tools-only main run: each leg quits the running game, launches
# its own, and quits it; nothing after this point needs a live game. (The
# tools-only osmium phase runs on the main game above, before this point:
# it IS the tools-only game, so no relaunch is needed for it.)
OSMIUM_EXTRA=""
if [ -n "$OSMIUM_BOTH_GAME" ]; then
    say "osmium cross-mod legs (both packages, then parent-only)"
    leg_both
    if [ -n "$PARENT_ONLY_GAME" ]; then
        leg_parent_only
    else
        echo "  PARENT_ONLY_GAME unset: parent-only leg skipped"
    fi
    OSMIUM_EXTRA=", and the osmium cross-mod legs pass (3x mekanism:ingot_osmium + 2 sticks craft the osmium pickaxe with ingredients consumed, grid empty and result-slot max_damage/durability_left 1024; gapped 2-ingot control empty; 5-ingot osmium helmet crafts; tools-only game refuses the ingot and its grid stays empty; parent-only game refuses the tools id)"
else
    echo "OSMIUM_BOTH_GAME unset: osmium cross-mod legs skipped (plain tools-only run)"
fi

echo "PASS: 72/72 items give, the creative tab lists all 72, documented stats read back parsed (max_damage, attribute modifiers, armour totals, break-tick speeds), 24/24 armour pieces equip into their own slot, the steel sword out-damages a stick, the pickaxe breaks stone and wears by 1, the paxel breaks a log while the pickaxe times out and breaks dirt in 8 ticks, the item tags answer, the lapis recipes craft with four empty controls, all eleven paxels craft from their three component tools with parsed output and consumed inputs (mixed-materials and wrong-rod steel controls empty), all six banner shields decorate from a patterned banner with the pattern components on the parsed result and the banner consumed (already-decorated, stick, three-stack and shield-alone controls empty), the steel shield blocking switch raises and releases with frame-diff proof (vanilla differential likewise), the alternate_armor and paxel advancements grant on their criterion items with the empty-inventory differential false, refined glowstone armour keeps piglins neutral (bare-head hostile and gold differentials parsed), armour trims apply in the smithing table with the parsed minecraft:trim component and template/addition consumed (wrong-template, wrong-addition, non-armour-base and missing-template controls empty) and all 240 trim combos read back parsed, unknown ids are refused${OSMIUM_EXTRA}"
