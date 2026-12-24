#!/usr/bin/env bash
set -uo pipefail
export LC_ALL=C
CLONE=/home/adlf/Desktop/all_the_mods_10_rust_rewrite
cd "$CLONE/ports/mekanismtools" || exit 1
export HORIZON_SDK_BASE="$CLONE/ports/_shared/sdk/ee172b7/channel"
export CARGO_INCREMENTAL=0
CHK=${CARGO_HORIZON_MOD:-$HOME/.cargo/bin/cargo-horizon-mod}
[ -x "$CHK" ] || CHK=$CLONE/ports/_shared/bin/horizon-ee172b7/cargo-horizon-mod
"$CHK" horizon-mod check mekanismtools.hmod
echo "check_exit=$?"
"$CHK" horizon-mod fits mekanismtools.hmod --build ee172b7
echo "fits_ee172b7_exit=$?"
"$CHK" horizon-mod fits mekanismtools.hmod --build nightly
echo "fitsnightly_exit=$?"
