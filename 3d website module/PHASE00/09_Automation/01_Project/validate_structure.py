"""Validate the MindPROS-3D project foundation. Read-only except for the report file.

usage: python validate_structure.py [--quiet]
Writes 00_Project_Management/08_Reports/Validation/structure_validation_latest.json; exit 1 on any failure.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mp_project as mp  # noqa: E402

ROOT_FILES = ["CLAUDE.md", "README.md", ".mcp.json", ".gitignore", ".env.example", "project.config.json", "requirements.txt"]
SKIP_WALK = {"10_Cache", "cache", "__pycache__", ".git", "graphify-out", "node_modules", "dist"}
SECRET_PATTERNS = [re.compile(p, re.I) for p in (
    r"(api[_-]?key|secret|password|access[_-]?token)\s*[\"']?\s*[:=]\s*[\"'][^\"'\s]{12,}[\"']",
    r"\bsk-[A-Za-z0-9_-]{20,}", r"\bAIza[0-9A-Za-z_-]{35}\b", r"\bghp_[A-Za-z0-9]{30,}\b")]
TEXT_EXT = {".json", ".md", ".py", ".txt", ".ps1", ".toml", ".yml", ".yaml", ".example"}


class Report:
    def __init__(self):
        self.checks = []

    def add(self, name, ok, detail="", items=None):
        self.checks.append({"check": name, "ok": bool(ok), "detail": detail, "items": (items or [])[:25]})

    @property
    def failed(self):
        return [c for c in self.checks if not c["ok"]]


def walk_files():
    for p in mp.ROOT.rglob("*"):
        if any(part in SKIP_WALK for part in p.relative_to(mp.ROOT).parts):
            continue
        yield p


def main():
    quiet = "--quiet" in sys.argv
    r = Report()
    d = mp.load_definition()

    missing = [f for f in ROOT_FILES if not (mp.ROOT / f).is_file()]
    r.add("root files present", not missing, f"{len(ROOT_FILES) - len(missing)}/{len(ROOT_FILES)}", missing)
    missing = [x for x in d["root_dirs"] if not (mp.ROOT / x).is_dir()]
    r.add("14 numbered root directories", len(d["root_dirs"]) == 14 and not missing, f"{14 - len(missing)}/14", missing)

    files = list(walk_files())
    bad_json = []
    for p in (f for f in files if f.suffix == ".json" and f.is_file()):
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            bad_json.append(f"{mp.rel(p)}: {e}")
    njson = sum(1 for f in files if f.suffix == ".json")
    r.add("all JSON metadata parses", not bad_json, f"{njson} files", bad_json)

    regs = {k: mp.read_json(mp.REG / v[0]) for k, v in mp.REGISTRIES.items()}
    schema_errs = []
    for kind in ("asset", "component", "lcg", "transition"):
        schema = mp.read_json(mp.SCHEMAS / f"{kind}.schema.json")
        for e in regs[kind][mp.REGISTRIES[kind][1]]:
            schema_errs += [f"{kind}: {x}" for x in mp.validate(e, schema)]
    r.add("registries match schemas", not schema_errs, "asset/component/lcg/transition", schema_errs)

    lcgs, comps = regs["lcg"]["lcgs"], regs["component"]["components"]
    r.add("nine registered LCGs", len(lcgs) == 9 and [g["lcg_id"] for g in lcgs] == [f"LCG0{i}" for i in range(1, 10)], f"{len(lcgs)}")
    ids = [c["component_id"] for c in comps]
    dups = sorted({x for x in ids if ids.count(x) > 1})
    r.add("exactly 42 unique components", len(ids) == 42 and not dups, f"{len(set(ids))} unique of {len(ids)}", dups)
    dist = {g["lcg_id"]: sum(1 for c in comps if c["lcg_id"] == g["lcg_id"]) for g in lcgs}
    r.add("component distribution per LCG", dist == d["expected_component_counts"], json.dumps(dist))
    expected_order = [cid for g in d["lcgs"] for cid, _ in g["components"]]
    order_ok = (ids == expected_order and [c["narrative_index"] for c in comps] == list(range(1, 43))
                and all(g["components"] == [c for c, _ in dg["components"]] for g, dg in zip(lcgs, d["lcgs"])))
    r.add("narrative order preserved (not sorted by ID)", order_ok, "registry order == brief order")
    p1011 = [c for c in ids if c.startswith(("P10-", "P11-"))]
    r.add("six internal P10/P11 components, no duplicates", sorted(p1011) == ["P10-C01", "P10-C02", "P10-C03", "P11-C01", "P11-C02", "P11-C03"], ", ".join(p1011))

    trs = regs["transition"]["transitions"]
    seq = [t for t in trs if t["type"] == "SEQUENTIAL"]
    r.add("8 sequential group transitions", len(seq) == 8 and [t["source"] for t in seq] == [f"LCG0{i}" for i in range(1, 9)], f"{len(seq)}")
    det = sorted((t["source"], t["destination"]) for t in trs if t["type"] == "INTERACTIVE_DETAIL")
    r.add("7 detail navigation links", det == sorted(map(tuple, d["detail_links"])), f"{len(det)}")
    tids = [t["transition_id"] for t in trs]
    r.add("unique transition IDs", len(tids) == len(set(tids)), f"{len(tids)}")

    asset_ids = [a["asset_id"] for a in regs["asset"]["assets"]]
    aset, cset = set(asset_ids), set(ids)
    bad_ref = []
    for c in comps:
        bad_ref += [f"{c['component_id']} -> asset {a}" for a in c["shared_assets"] if a not in aset]
        for k in ("previous_component", "next_component"):
            if c[k] and c[k] not in cset:
                bad_ref.append(f"{c['component_id']}.{k} -> {c[k]}")
    for g in lcgs:
        bad_ref += [f"{g['lcg_id']} -> asset {a}" for a in g["device_ids"] + g["context_asset_ids"] if a not in aset]
    for t in trs:
        bad_ref += [f"{t['transition_id']} -> {x}" for x in (t["source_component"], t["destination_component"]) if x not in cset]
    for a in regs["asset"]["assets"]:
        if a.get("proposed_parent") and a["proposed_parent"] not in aset:
            bad_ref.append(f"{a['asset_id']}.proposed_parent -> {a['proposed_parent']}")
    graph = mp.read_json(mp.DEPS / "dependency_graph.json")
    nodes = {n["id"] for n in graph["nodes"]}
    bad_ref += [f"graph edge {e['from']}->{e['to']}" for e in graph["edges"] if e["from"] not in nodes or e["to"] not in nodes]
    r.add("dependency references valid", not bad_ref, f"{len(graph['edges'])} graph edges", bad_ref)
    r.add("no duplicate asset IDs or folders", len(asset_ids) == len(set(asset_ids))
          and len({a["path"] for a in regs["asset"]["assets"]}) == len(asset_ids), f"{len(asset_ids)} assets")

    gaps = []
    for c in comps:
        base = mp.ROOT / c["path"]
        if base.name != f"{c['component_id']}_{c['name'].replace(' ', '_')}":
            gaps.append(f"name {base.name}")
        gaps += [f"{c['component_id']}/{x}" for x in mp.COMPONENT_DIRS if not (base / x).is_dir()]
        gaps += [f"{c['component_id']}/{x}" for x in mp.component_files(c) if not (base / x).is_file()]
        meta = mp.read_json(base / "component.json") or {}
        if meta.get("component_id") != c["component_id"]:
            gaps.append(f"{c['component_id']}/component.json id mismatch")
    for a in regs["asset"]["assets"]:
        base = mp.ROOT / a["path"]
        gaps += [f"{a['asset_id']}/{x}" for x in mp.ASSET_DIRS if not (base / x).is_dir()]
        gaps += [f"{a['asset_id']}/{x}" for x in ("ASSET.md", "asset.json", "state.json", "dimensions.json",
                                                  "dependencies.json", "connection_points.json") if not (base / x).is_file()]
    for g in lcgs:
        base = mp.ROOT / g["path"]
        gaps += [f"{g['lcg_id']}/_Group/{x}" for x in mp.LCG_GROUP_DIRS if not (base / "_Group" / x).is_dir()]
    for t in trs:
        gaps += [f"{t['transition_id']}/{x}" for x in mp.TRANSITION_DIRS if not (mp.ROOT / t["path"] / x).is_dir()]
    r.add("entity folders follow templates", not gaps, "assets, LCGs, components, transitions", gaps)

    tmpl = ["03_Asset_Library/_Asset_Template", "07_LCG_Production/_LCG_Template", "07_LCG_Production/_Component_Template",
            "07_LCG_Production/_Scene_Template", "08_Transitions/_Transition_Template",
            "09_Automation/06_Checkpoint_Manager/_Checkpoint_Template"]
    miss = [x for x in tmpl if not (mp.ROOT / x).is_dir()]
    r.add("templates present", not miss, f"{len(tmpl) - len(miss)}/{len(tmpl)}", miss)
    mwmiss = [x for x in d["checkpoint_levels"]["master_workstation"] if not (mp.MASTER / "10_Checkpoints" / x).is_dir()]
    r.add("master workstation checkpoint folders", not mwmiss, f"{10 - len(mwmiss)}/10", mwmiss)

    statuses = set(d["status_values"])
    bad_status, unapproved = [], []
    for kind, (_, key, idk) in mp.REGISTRIES.items():
        for e in regs[kind][key]:
            if e["status"] not in statuses:
                bad_status.append(f"{e[idk]}={e['status']}")
            if e["status"] in mp.APPROVAL_STATUSES or e.get("approved") is True:
                st = mp.read_json(mp.ROOT / e["path"] / "state.json") or {}
                if not any(h.get("user_approved") for h in st.get("history", [])):
                    unapproved.append(e[idk])
    r.add("status values valid", not bad_status, "", bad_status)
    r.add("nothing approved without owner approval", not unapproved, "", unapproved)
    ps = mp.read_json(mp.STATE / "project_state.json")
    r.add("project state readable", ps is not None and ps.get("total_components") == 42,
          f"phase={ps.get('phase')!r} (set only on owner instruction)")

    blends = [f for f in files if f.suffix == ".blend"]
    bad_blend = []
    for b in blends:
        head = b.read_bytes()[:7] if b.stat().st_size else b""
        if not (head.startswith(b"BLENDER") or head[:4] == b"\x28\xb5\x2f\xfd" or head[:2] == b"\x1f\x8b"):
            bad_blend.append(mp.rel(b))
    r.add("no invalid .blend files", not bad_blend, f"{len(blends)} .blend file(s)", bad_blend)

    tiny_py = [mp.rel(f) for f in files if f.suffix == ".py" and f.stat().st_size < 60]
    r.add("no empty placeholder scripts", not tiny_py, "", tiny_py)
    sr = mp.read_json(mp.REG / "script_registry.json")
    false_impl = [s["path"] for s in sr["scripts"] if s["status"] == "IMPLEMENTED" and not (mp.ROOT / s["path"]).is_file()]
    impl = sum(1 for s in sr["scripts"] if s["status"] != "PLANNED")
    r.add("script registry truthful", not false_impl, f"{impl} implemented, {len(sr['scripts']) - impl} planned", false_impl)

    spaces = [mp.rel(p) for p in files if p.is_dir() and " " in p.name and p.relative_to(mp.ROOT).parts[0] in d["root_dirs"]]
    r.add("no spaces in generated names", not spaces, "", spaces)

    leaks = []
    for f in files:
        if f.is_file() and (f.suffix in TEXT_EXT or f.name.startswith(".env")) and f.stat().st_size < 2_000_000:
            text = f.read_text(encoding="utf-8", errors="ignore")
            leaks += [mp.rel(f) for pat in SECRET_PATTERNS if pat.search(text)]
    r.add("no exposed credentials", not leaks and not (mp.ROOT / ".env").exists(), "pattern scan of text files", sorted(set(leaks)))

    mcp = mp.read_json(mp.ROOT / ".mcp.json") or {}
    servers = mcp.get("mcpServers", {})
    gp = servers.get("goal-planner", {})
    gw_ok = bool(gp) and Path(gp.get("args", [""])[0]).is_file()
    r.add("MCP configuration (goal-planner, blenderwright)", gw_ok and "blenderwright" in servers,
          f"servers: {', '.join(servers)}; approval/connection status is checked in Claude Code (claude mcp list)")

    report = {"generated": mp.now(), "passed": len(r.checks) - len(r.failed), "failed": len(r.failed), "checks": r.checks}
    out = mp.REPORTS / "Validation" / "structure_validation_latest.json"
    mp.write_json(out, report)
    for c in r.checks:
        if not quiet or not c["ok"]:
            print(f"{'PASS' if c['ok'] else 'FAIL'}  {c['check']:<48} {c['detail']}")
            for i in (c["items"] if not c["ok"] else [])[:5]:
                print(f"        - {i}")
    print(f"\n{report['passed']} passed, {report['failed']} failed  (report: {mp.rel(out)})")
    sys.exit(1 if r.failed else 0)


if __name__ == "__main__":
    main()
