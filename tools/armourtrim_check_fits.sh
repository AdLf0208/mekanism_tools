#!/usr/bin/env bash
set -uo pipefail
export LC_ALL=C
CLONE=/home/adlf/Desktop/all_the_mods_10_rust_rewrite
cd "$CLONE/ports/mekanismtools" || exit 1
export HORIZON_SDK_BASE="$CLONE/ports/_shared/sdk/7ec3f5b/channel"
export CARGO_INCREMENTAL=0
CHK=${CARGO_HORIZON_MOD:-$CLONE/ports/_shared/bin/horizon-7ec3f5b/cargo-horizon-mod}
[ -x "$CHK" ] || CHK=$HOME/.cargo/bin/cargo-horizon-mod
"$CHK" horizon-mod check mekanismtools.hmod
echo "check_exit=$?"
"$CHK" horizon-mod fits mekanismtools.hmod --build 7ec3f5b
echo "fits7ec_exit=$?"
"$CHK" horizon-mod fits mekanismtools.hmod --build nightly
echo "fitsnightly_exit=$?"
