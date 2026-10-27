"""Still Life files outside trees/ that depend on the vanilla trunk/leaf blocks of the trees we replaced.

* marker_rename: palm_trunk places `oak_wood` marker blocks; the separate `palm_crown` placed features scan upward for them in their
  *placement* predicates. Those predicates must follow the renamed marker or the second crown pass never finds a palm
  (palms without crowns, crowns half finished).
* tree_vicinity: leaf litter and forest-floor patches fire where logs/leaves are overhead. NS ids are appended to those lists.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field

from common import Jar
from trees import FileCfg, role_of


@dataclass
class CompanionFile:
    kind: str                 # "marker_rename" | "tree_vicinity"
    path: str                 # relative to data/still_life/worldgen/, no .json
    json: dict
    changed: int = 0          # matching_blocks lists touched
    details: list = field(default_factory=list)   # (from, to) pairs or ("+", id)


def _walk(node, fn):
    if isinstance(node, dict):
        if str(node.get("type", "")).endswith("matching_blocks") and "blocks" in node:
            fn(node)
        for v in node.values():
            _walk(v, fn)
    elif isinstance(node, list):
        for v in node:
            _walk(v, fn)


def _as_list(b):
    return [b] if isinstance(b, str) else list(b)


def marker_rename(src: dict, produced: set, target: dict) -> tuple[dict, int, list]:
    """Rename ids in matching_blocks lists that the species itself places: produced vanilla id -> NS block of the same role."""
    out = copy.deepcopy(src)
    count = 0
    seen = []

    def fn(node):
        nonlocal count
        new, hit = [], False
        for x in _as_list(node["blocks"]):
            r = role_of(x) if isinstance(x, str) and not x.startswith("#") else None
            if r and x in produced:
                new.append(target[r])
                seen.append((x, target[r]))
                hit = True
            else:
                new.append(x)
        if hit:
            node["blocks"] = list(dict.fromkeys(new))
            count += 1

    _walk(out, fn)
    return out, count, sorted(set(seen))


def tree_vicinity(src: dict, ns_by_role: dict) -> tuple[dict, int, list]:
    """Append NS leaves/logs/wood to every matching_blocks list that already names vanilla ones of that role."""
    out = copy.deepcopy(src)
    count = 0
    added: set = set()

    def fn(node):
        nonlocal count
        lst = _as_list(node["blocks"])
        roles = {role_of(x) for x in lst if isinstance(x, str) and not x.startswith("#")} - {None}
        extra = []
        for r in ("leaves", "log", "wood"):
            if r in roles:
                extra += [b for b in ns_by_role.get(r, []) if b not in lst]
        if extra:
            node["blocks"] = lst + extra
            added.update(extra)
            count += 1

    _walk(out, fn)
    return out, count, sorted(added)


def plan_companions(mapping: dict, cfgs: dict[str, FileCfg], produced_by_species: dict, sl: Jar) -> list[CompanionFile]:
    comp = mapping.get("companions", {})
    results: list[CompanionFile] = []
    species_cfg = {}
    for cfg in cfgs.values():
        species_cfg.setdefault(cfg.species, cfg)

    for entry in comp.get("marker_rename", []):
        cfg = species_cfg.get(entry["species"])
        if cfg is None:
            continue  # species not mapped (e.g. removed): nothing to follow
        target = {"log": cfg.log, "wood": cfg.wood, "leaves": cfg.leaves[0][0] if cfg.leaves else None}
        produced = produced_by_species.get(entry["species"], set())
        for p in entry["files"]:
            src = sl.read_json(f"data/still_life/worldgen/{p}.json")
            out, n, seen = marker_rename(src, produced, target)
            cf = CompanionFile("marker_rename", p, out, n, seen)
            if n == 0:
                raise SystemExit(f"marker_rename found nothing to rename in {p}; Still Life changed?")
            results.append(cf)

    ns_by_role = {"leaves": [], "log": [], "wood": []}
    for sp, cfg in species_cfg.items():
        if cfg.replace_with:
            continue
        for b, _ in cfg.leaves:
            ns_by_role["leaves"].append(b)
        ns_by_role["log"].append(cfg.log)
        ns_by_role["wood"].append(cfg.wood)
    for s in mapping.get("scoped", []):          # biome-scoped species (palo verde, saxaul, wisteria) are overhead trees too
        ns_by_role["leaves"] += [l["block"] for l in s["leaves"]]
        ns_by_role["log"].append(s["log"])
        ns_by_role["wood"].append(s["wood"])
    ns_by_role = {k: list(dict.fromkeys(v)) for k, v in ns_by_role.items()}
    for p in comp.get("tree_vicinity", []):
        src = sl.read_json(f"data/still_life/worldgen/{p}.json")
        out, n, added = tree_vicinity(src, ns_by_role)
        if n == 0:
            raise SystemExit(f"tree_vicinity found no vanilla log/leaf lists in {p}; Still Life changed?")
        results.append(CompanionFile("tree_vicinity", p, out, n, [("+", a) for a in added]))
    return results
