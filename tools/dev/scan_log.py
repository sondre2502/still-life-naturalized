#!/usr/bin/env python3
"""Scan a Minecraft/NeoForge log for datapack and worldgen problems. Test tooling.

    python tools/dev/scan_log.py run/server/logs/latest.log [more logs...]

Prints every suspicious line (grouped, with counts). "Detected setBlock in a far chunk" lines are grouped by the placed
feature that caused them, so it is obvious whether the culprit is Still Life / VanillaBackport (pre-existing) or one of ours
(still_life_naturalized: / natures_spirit: features). Exits 1 if anything suspicious other than far-chunk lines remains, or if a
far-chunk line is caused by a feature this project adds.
"""
import re
import sys
from collections import Counter, OrderedDict

PATTERNS = [
    r"unknown block", r"unknown (?:property|feature|type|registry|element)", r"failed to parse", r"couldn'?t parse",
    r"parsing error", r"error loading", r"missing (?:feature|block|property|element|registry)", r"no key", r"not a valid",
    r"feature order cycle", r"exception", r"\bat [a-z]+\.[a-z.]+\(", r"Failed to load", r"Failed to read",
    r"invalid (?:property|value)", r"unbound (?:value|element)", r"Unbound values", r"Couldn't load tag", r"missing tag",
    r"/ERROR\]", r"crash",
]
IGNORE = [r"mixin/\]: Error loading class", r"mousetweaks", r"jeresources"]
FAR = re.compile(r"Detected setBlock in a far chunk.*currently generating: ResourceKey\[[^\]]*? / ([^\]]+)\]")
rx = re.compile("|".join(PATTERNS), re.I)
ig = re.compile("|".join(IGNORE), re.I)
ts = re.compile(r"^\[[0-9a-zäöå.: ]+\] ", re.I)
OURS = ("still_life_naturalized:", "natures_spirit:")


def main():
    rc = 0
    for path in sys.argv[1:]:
        susp, far = OrderedDict(), Counter()
        with open(path, encoding="utf-8", errors="replace") as f:
            for i, l in enumerate(f, 1):
                m = FAR.search(l)
                if m:
                    far[m.group(1)] += 1
                    continue
                if rx.search(l) and not ig.search(l):
                    susp.setdefault(ts.sub("", l.rstrip())[:300], []).append(i)
        print(f"=== {path}")
        print(f"{len(susp)} suspicious line(s) (excluding far-chunk):")
        for k, v in susp.items():
            print(f"   [{len(v)}x, first line {v[0]}] {k}")
        print(f"far-chunk setBlock errors: {sum(far.values())}")
        for k, v in far.most_common():
            ours = k.startswith(OURS)
            print(f"   {v:4d}  {k}{'   <-- OURS' if ours else ''}")
            if ours:
                rc = 1
        if susp:
            rc = 1
    sys.exit(rc)


if __name__ == "__main__":
    main()
