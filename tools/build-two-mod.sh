#!/usr/bin/env bash
# Build and export the TWO-package game the osmium cross-mod slice needs:
# `mekanismtools` (this port, 0.2.2) + `mekanism` (the parent, delivered
# 0.2.21 package), so the 10 osmium shaped recipes in this port can craft
# against the parent's `mekanism:ingot_osmium` under `c:ingots/osmium`.
#
# The bundle is assembled from the two DELIVERED `.hmod` files (unzip), not
# from the sibling port's source tree: `ports/mekanism` is read-only for this
# slice, and its delivered bytes are exactly what gets loaded. Both zip
# sha256s are printed before the build and must match the census in
# tools/osmium_surface.py. The pattern is
# `ports/industrialization_overdrive/tools/build-two-mod.sh` (source folders);
# here the folders are the delivered packages extracted, per the slice brief
# ("state exactly which delivered bytes you load, sha256").
#
#   build-two-mod.sh            # build + export, then print the e2e environment
#   build-two-mod.sh env        # print the environment of the last export
#   build-two-mod.sh rebuild    # force a fresh launcher build
#
# Nothing is written outside `$BUNDLE` (under the e2e cache root, never /tmp)
# and `~/.cache/horizon-e2e/`; both ports are only read. Run through the slot
# runner (BUILD_LOCAL=1 scoped, as the stats slice's launcher build).
set -euo pipefail

CAMPAIGN=${CAMPAIGN:-/home/adlf/Desktop/all_the_mods_10_rust_rewrite}
PIN=ee172b7b26ebc080a62d0914363e5e3c4de68c84
MIXINS=4b21053b491513f3991272cca1898e39889de06c
PIN8=${PIN:0:7}
NAME=mekanismtools-two-mod
E2E_ROOT=${HORIZON_E2E_ROOT:-$HOME/.cache/horizon-e2e}
BUNDLE=${BUNDLE:-$E2E_ROOT/scratch/$NAME-bundle}
OUT=$E2E_ROOT/$PIN8/$NAME
CONTROL=$E2E_ROOT/$PIN8/control
TOOLS_ONLY=$E2E_ROOT/$PIN8/mekanismtools
PARENT_ONLY=$E2E_ROOT/$PIN8/mekanism
LAUNCHER=$CAMPAIGN/ports/_shared/bin/launcher-0.2.123/horizon-launcher
VERSIONS=$E2E_ROOT/root/data/horizon-launcher/versions
TAG_NIGHTLY=nightly-2026-12-24-$PIN8
RES=$VERSIONS/$TAG_NIGHTLY/.local/horizon-client/26.4.1

# mod-id -> delivered package (parent is sibling read-only: zip only)
declare -A PKG=(
    [mekanismtools]="$CAMPAIGN/ports/mekanismtools/mekanismtools.hmod"
    [mekanism]="$CAMPAIGN/ports/mekanism/mekanism.hmod"
)
MODS="mekanismtools mekanism"

launcher() {
    env XDG_DATA_HOME=$E2E_ROOT/root/data XDG_CONFIG_HOME=$E2E_ROOT/root/config \
        HORIZON_SDK_BASE=$CAMPAIGN/ports/_shared/sdk/ee172b7/channel \
        HOME=$E2E_ROOT/root/home "$LAUNCHER" "$@"
}

env_block() {
    printf 'export GAME_BOTH=%q\n' "$OUT/horizon-client"
    printf 'export CTL=%q\n' "$OUT/horizon-ctl"
    printf 'export CONTROL_GAME=%q\n' "$CONTROL/horizon-client"
    printf 'export GAME_TOOLS_ONLY=%q\n' "$TOOLS_ONLY/horizon-client"
    printf 'export GAME_PARENT_ONLY=%q\n' "$PARENT_ONLY/horizon-client"
    printf 'export RES=%q\n' "$RES"
    printf 'export HORIZON_RES=%q\n' "$RES"
    printf 'export E2E_TMP=%q\n' "$E2E_ROOT/scratch"
    printf 'export SOCK=%q\n' "$E2E_ROOT/scratch/mekanismtools-e2e.sock"
}

if [ "${1:-build}" = env ]; then
    env_block
    exit 0
fi

[ -x "$LAUNCHER" ] || { echo "missing launcher: $LAUNCHER (run ports/tools/launcher-game.sh ensure)" >&2; exit 1; }
[ -d "$RES" ] || { echo "missing prepared resources: $RES" >&2; exit 1; }

for mod in $MODS; do
    pkg=${PKG[$mod]}
    [ -f "$pkg" ] || { echo "missing delivered package: $pkg" >&2; exit 1; }
    echo "$mod delivered: $pkg size=$(stat -c %s "$pkg") sha256=$(sha256sum "$pkg" | cut -d' ' -f1)" >&2
    python3 - "$pkg" "$PIN" "$MIXINS" "$mod" <<'PY' || exit 3
import sys, tomllib, zipfile
pkg, pin, mixins, want_id = sys.argv[1:]
with zipfile.ZipFile(pkg) as z:
    m = tomllib.loads(z.read("horizon-mod.toml").decode())
native = m.get("native") or {}
if m.get("id") != want_id or native.get("horizon") != pin or native.get("mixins") != mixins:
    print(f"{pkg}: id={m.get('id')} horizon={native.get('horizon')} mixins={native.get('mixins')}, "
          f"expected {want_id} {pin} / {mixins}", file=sys.stderr)
    raise SystemExit(1)
print(f"{m.get('id')} {m.get('version')}: {native['horizon'][:7]} / {native['mixins'][:7]} (delivered zip)")
PY
done

if [ "${1:-build}" = rebuild ] || [ ! -x "$OUT/horizon-client" ]; then
    rm -rf "$BUNDLE"
    mkdir -p "$BUNDLE" "$E2E_ROOT/scratch"
    for mod in $MODS; do
        mkdir -p "$BUNDLE/$mod"
        python3 -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" "${PKG[$mod]}" "$BUNDLE/$mod"
        echo "extracted delivered ${PKG[$mod]} -> $BUNDLE/$mod ($(find "$BUNDLE/$mod" -type f | wc -l) files)" >&2
    done

    before=$(launcher versions --installed --json | python3 -c 'import json,sys; print(" ".join(json.load(sys.stdin).get("installed",[])))')
    launcher native-build "$BUNDLE" --instance e2e --trust-native-code --json >&2
    after=$(launcher versions --installed --json | python3 -c 'import json,sys; print(" ".join(json.load(sys.stdin).get("installed",[])))')

    tag=""
    for t in $after; do
        case " $before " in *" $t "*) continue ;; esac
        ok=1
        for mod in $MODS; do [ -d "$VERSIONS/$t/horizon-native-mods/$mod" ] || ok=0; done
        [ "$ok" = 1 ] && tag=$t
    done
    if [ -z "$tag" ]; then
        tag=$(ls -1dt "$VERSIONS"/native-$PIN8-* 2>/dev/null | while read -r d; do
            ok=1
            for mod in $MODS; do [ -d "$d/horizon-native-mods/$mod" ] || ok=0; done
            [ "$ok" = 1 ] && { echo "${d##*/}"; break; }
        done)
    fi
    [ -n "$tag" ] || { echo "native-build produced no version carrying both packages" >&2; exit 4; }

    export_one() { # tag outdir
        local t=$1 o=$2 f
        rm -rf "$o"
        mkdir -p "$o"
        for f in "$VERSIONS/$t"/horizon-client "$VERSIONS/$t"/horizon-ctl \
                 "$VERSIONS/$t"/lib*.so "$VERSIONS/$t"/horizon-wasm-std.wasm \
                 "$VERSIONS/$t"/research-lock.json "$VERSIONS/$t"/PLAY.txt; do
            [ -e "$f" ] && { ln -f "$f" "$o/" 2>/dev/null || cp -a "$f" "$o/"; }
        done
        cp -a "$VERSIONS/$t/horizon-native-mods" "$o/"
        [ -f "$VERSIONS/$t/native-mods.json" ] && cp -a "$VERSIONS/$t/native-mods.json" "$o/"
    }

    export_one "$tag" "$OUT"
    [ -x "$CONTROL/horizon-client" ] || export_one "$TAG_NIGHTLY" "$CONTROL"
    echo "exported $tag to $OUT" >&2
    ls -1 "$OUT/horizon-native-mods" >&2
    cat "$OUT/native-mods.json" >&2 2>/dev/null || true
fi
env_block
