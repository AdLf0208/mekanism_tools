#!/usr/bin/env python3
"""Prove the carried advancements grant on their criteria, in game.

The jar's six advancements are single `minecraft:inventory_changed`
criteria over any-of item lists (notes.md, advancements section).
There is no `execute if advancement` condition at this pin (vanilla
26.3's execute conditions have none either), so grant state is read
parsed through the revoke probe: `advancement revoke @s only <id>`
succeeds (chat "Revoked advancement ...") exactly when the
advancement was granted, and fails ("Couldn't revoke ...") when it
was not. The probe itself revokes, so each phase re-revokes first.

For two families (alternate_armor, paxel):
  - differential: empty inventory -> probe says not granted;
  - give a criterion item (steel helmet / steel paxel), wait for the
    inventory-change tick, probe says granted — by criteria, since
    the only grant between probe and give is the item arriving.

SELFTEST=1 inverts the first differential (expects granted with an
empty inventory), which MUST fail naming the observed probe reply.
This leg runs before the shield leg in tools/e2e.sh, so in a plain
SELFTEST=1 run this inversion is the first failure.

Called by tools/e2e.sh: argv = SOCK CTL. Exits 1 listing failures.
"""
import json
import os
import subprocess
import sys

SELFTEST = os.environ.get("SELFTEST", "0") == "1"


def main() -> None:
    sock, ctl = sys.argv[1], sys.argv[2]

    def run(*args):
        out = subprocess.run([ctl, "--socket", sock, *args],
                             text=True, capture_output=True)
        try:
            return json.loads(out.stdout)
        except json.JSONDecodeError:
            raise SystemExit(f"ctl {' '.join(args)}: {out.stdout}{out.stderr}")

    def try_run(*args):
        out = subprocess.run([ctl, "--socket", sock, *args],
                             text=True, capture_output=True)
        return out.returncode, out.stdout, out.stderr

    def command(line):
        reply = run("command", line)
        print(f"command {line!r} -> {json.dumps(reply)[:220]}")
        return reply

    def wait(ticks=6):
        run("wait", str(ticks))

    def probe(advancement: str) -> tuple[bool, str]:
        """True if currently granted (revoke succeeds); also revokes."""
        reply = command(f"advancement revoke @s only {advancement}")
        chat = " ".join(reply.get("chat", []))
        return chat.startswith("Revoked the advancement"), chat

    failures = []
    command("advancement revoke @s everything")
    wait(6)
    command("clear @s")
    wait(6)

    for adv, item in (("mekanismtools:alternate_armor",
                       "mekanismtools:steel_helmet"),
                      ("mekanismtools:paxel", "mekanismtools:steel_paxel")):
        label = adv.split(":")[1]
        command(f"advancement revoke @s only {adv}")
        wait(4)
        before, chat = probe(adv)
        print(f"{label} before give: granted={before} ({chat[:120]})")
        if SELFTEST and label == "alternate_armor":
            if not before:
                failures.append(
                    "SELFTEST expecting alternate_armor granted with "
                    f"empty inventory but observed not granted ({chat[:120]})")
        elif before:
            failures.append(f"{label} granted with empty inventory "
                            "(differential broken)")
        rc, so, _ = try_run("give", item, "1")
        print(f"give {item}: rc={rc} {so.strip()[:160]}")
        wait(14)
        after, chat = probe(adv)
        print(f"{label} after give: granted={after} ({chat[:120]})")
        if not after and not SELFTEST:
            failures.append(f"{label} not granted after giving criterion "
                            f"item {item} (inventory_changed)")

    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        raise SystemExit(1)
    print("advancement PASS: alternate_armor and paxel stay ungranted "
          "with an empty inventory and grant on their criterion items "
          "(parsed revoke-probe replies)")


if __name__ == "__main__":
    main()
