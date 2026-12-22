"""Create or complete the MindPROS-3D project structure. Safe to run repeatedly.

usage: python initialize_project.py [--dry-run]

- Creates missing folders and stub files only; never overwrites or deletes anything.
- Registries are merged by ID: new entries are added, existing entries (and their
  statuses/progress) are left untouched.
- Derived summaries (script registry existence flags, progress counts, dependency graph)
  are regenerated because they hold no unique data.
- Never sets or changes the project phase.
"""
import argparse
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mp_project as mp  # noqa: E402

STATIC_TREES = {
    "00_Project_Management": ["01_Documentation/Source_Documents", "02_Registries", "03_Dependencies", "04_Project_State",
                              "05_Progress", "06_Decisions", "07_Schemas", "08_Reports/Integration",
                              "08_Reports/Benchmarks", "08_Reports/Validation", "08_Reports/Production"],
    "01_Tools": ["01_Rust", "02_Blender/MCP", "02_Blender/Addons", "02_Blender/Extensions", "03_FFmpeg", "04_Configuration",
                 "05_Tests/Sculta", "05_Tests/Hullyeah", "05_Tests/Jolteon", "05_Tests/BoneDry", "05_Tests/Goal_Planner",
                 "05_Tests/Blender_MCP", "05_Tests/Interoperability", "05_Tests/Benchmarks"],
    "02_Visual_References": [
        "01_Art_Direction/Moodboards", "01_Art_Direction/Color_Palette", "01_Art_Direction/Typography", "01_Art_Direction/Branding",
        "01_Art_Direction/Visual_Style", "02_Workstation/Overall_Layout", "02_Workstation/Front_View", "02_Workstation/Side_View",
        "02_Workstation/Top_View", "02_Workstation/First_Person_View", "02_Workstation/Approved_Layout",
        "03_Product_References/HYTE_Y70", "03_Product_References/Processor", "03_Product_References/Motherboard",
        "03_Product_References/Codex_Micro", "03_Product_References/DGX_Spark", "03_Product_References/Odyssey_G8",
        "03_Product_References/Government_Monitor", "03_Product_References/Keychron_Q6_Max", "03_Product_References/Mouse",
        "03_Product_References/Accessories", "04_Nano_Banana/Prompts", "04_Nano_Banana/Generated", "04_Nano_Banana/Selected",
        "04_Nano_Banana/Approved", "05_Google_Flow/Prompts", "05_Google_Flow/Generated_Videos", "05_Google_Flow/Extracted_Frames",
        "05_Google_Flow/Approved_Motion", "06_Cinematic_References/Camera_Movements", "06_Cinematic_References/Lighting",
        "06_Cinematic_References/Macro_Photography", "06_Cinematic_References/Product_Photography",
        "06_Cinematic_References/Transitions", "07_Reference_Index"],
    "04_Material_Library": ["07_PBR_Textures/Base_Color", "07_PBR_Textures/Roughness", "07_PBR_Textures/Metallic",
                            "07_PBR_Textures/Normal", "07_PBR_Textures/Displacement", "08_HDRI", "09_Procedural_Materials",
                            "10_Shader_Library", "11_Material_Previews"],
    "05_Blender": ["01_Configuration"] + [f"02_Scripts/{d}" for d in (
        "Core", "Assets", "Materials", "Lighting", "Cameras", "Animation", "Connectivity", "Effects", "Rendering",
        "Compositing", "Utilities")] + ["03_Material_Presets", "04_Lighting_Presets", "05_Camera_Rigs", "06_Geometry_Nodes",
                                        "07_Shader_Nodes", "08_Compositing_Nodes", "09_Animation_Presets", "10_Templates",
                                        "11_Tests", "12_Logs"],
    "06_Master_Workstation": ["01_Layout", "02_Assembly", "03_Connectivity", "04_Global_Lighting", "05_Global_Cameras",
                              "06_Global_Materials", "07_Composition", "08_Validation/Geometry", "08_Validation/Scale",
                              "08_Validation/Intersections", "08_Validation/Connectivity", "08_Validation/Visual_Continuity",
                              "09_Previews/Front", "09_Previews/Side", "09_Previews/Top", "09_Previews/First_Person",
                              "09_Previews/Wide", "09_Previews/Macro", "09_Previews/Cinematic", "11_Approved"],
    "08_Transitions": ["01_Sequential", "02_Interactive", "03_Return_Paths", "04_Intra_Group", "05_Shared_Effects",
                       "06_Signal_Routes", "07_Camera_Paths", "08_Validation"],
    "09_Automation": ["01_Project", "02_Goal_Planner/Plans", "02_Goal_Planner/Recipes", "02_Goal_Planner/Manifests",
                      "02_Goal_Planner/Receipts", "02_Goal_Planner/Validation", "03_Asset_Generation", "04_Dependency_Manager",
                      "05_Preview_Generation", "06_Checkpoint_Manager", "07_Render_Manager", "08_FFmpeg", "09_Validation",
                      "10_Commands", "11_Tests", "12_Logs"],
    "10_Cache": ["Goal_Planner", "Sculta", "Hullyeah", "Jolteon", "BoneDry", "Blender/Simulations", "Blender/Geometry",
                 "Blender/Temporary", "Textures", "Render_Cache", "Preview_Cache", "Build_Cache", "Temporary"],
    "11_Renders": ["01_Asset_Previews", "02_Workstation_Previews", "03_Component_Previews", "04_Animation_Previews",
                   "05_Transition_Previews", "06_Cinematic_Keyframes"] + [f"07_Final_Components/LCG0{i}" for i in range(1, 10)]
                  + ["08_Final_Transitions", "09_Final_Groups", "10_Master_Sequence", "11_Image_Sequences/PNG",
                     "11_Image_Sequences/EXR", "11_Image_Sequences/WebP", "12_Web_Optimized/MP4", "12_Web_Optimized/WebM",
                     "12_Web_Optimized/WebP", "12_Web_Optimized/Posters", "12_Web_Optimized/Thumbnails",
                     "13_Render_Manifests", "14_Render_Logs"],
    "12_Website": ["01_Manifests", "02_Content", "03_Video_Exports", "04_Image_Sequences", "05_Posters", "06_Thumbnails",
                   "07_Scroll_Timelines", "08_Interaction_Maps", "09_Integration_Tests"],
    "13_Archive": ["Superseded_Assets", "Superseded_Workstations", "Superseded_Components", "Superseded_Scenes",
                   "Superseded_Transitions", "Superseded_Renders", "Release_Manifests", "Checkpoint_Store"],
}

MAT_PREFIX = {"01_Metals": "Metal", "02_Glass": "Glass", "03_Plastics": "Plastic", "04_Electronics": "Electronic",
              "05_Emissive": "Emissive", "06_Environment": "Env"}


# ---------------------------------------------------------------- build canonical records
def build_records(d):
    device_lcgs = {}
    for g in d["lcgs"]:
        for a in g["device_ids"] + g["context_asset_ids"]:
            device_lcgs.setdefault(a, []).append(g["id"])
    parents = {k: v for k, v in d["proposed_subassemblies"].items() if not k.startswith("_")}

    assets = []
    for cat in d["asset_categories"]:
        for aid, name in cat["assets"]:
            folder = name if cat.get("folder_without_id") else f"{aid}_{name}"
            assets.append({
                "asset_id": aid, "name": name.replace("_", " "), "category": cat["name"], "status": "PLANNED",
                "version": None, "dimensions": None, "source_references": [], "geometry_source": None, "blender_file": None,
                "materials": [], "dependencies": [], "connection_points": [], "approved": False,
                "confirmation": "CONFIRMED_DEVICE_ASSIGNMENT" if aid in device_lcgs else "PENDING_WORKSTATION_DESIGN",
                "assigned_lcgs": device_lcgs.get(aid, []), "proposed_parent": parents.get(aid),
                "path": f"03_Asset_Library/{cat['dir']}/{folder}"})

    flat = [(g, cid, name) for g in d["lcgs"] for cid, name in g["components"]]
    dest = {}
    for src, page in d["detail_links"]:
        dest.setdefault(src, []).append(page)
    components = []
    for i, (g, cid, name) in enumerate(flat):
        folder = f"{cid}_{name.replace(' ', '_')}"
        components.append({
            "component_id": cid, "name": name, "lcg_id": g["id"], "status": "PLANNED",
            "device_id": g["device_ids"][0] if g["device_ids"] else None,
            "shared_assets": g["device_ids"] + g["context_asset_ids"], "local_assets": [], "destinations": dest.get(cid, []),
            "scenes": [], "approved_version": None, "current_checkpoint": None, "master_workstation_version": None,
            "narrative_index": i + 1, "lcg_order": [c for c, _ in g["components"]].index(cid) + 1,
            "previous_component": flat[i - 1][1] if i else None,
            "next_component": flat[i + 1][1] if i + 1 < len(flat) else None,
            "path": f"07_LCG_Production/{g['folder']}/{folder}"})

    lcgs = []
    for i, g in enumerate(d["lcgs"]):
        lcgs.append({
            "lcg_id": g["id"], "name": g["name"], "status": "PLANNED", "components": [c for c, _ in g["components"]],
            "component_count": len(g["components"]), "device_ids": g["device_ids"], "context_asset_ids": g["context_asset_ids"],
            "device_assignment": "CONFIRMED" if g["device_ids"] else "TBD", "device_note": g["device_note"],
            "previous_lcg": d["lcgs"][i - 1]["id"] if i else None,
            "next_lcg": d["lcgs"][i + 1]["id"] if i + 1 < len(d["lcgs"]) else None,
            "approved_version": None, "path": f"07_LCG_Production/{g['folder']}"})

    transitions = []
    for a, b in zip(d["lcgs"], d["lcgs"][1:]):
        transitions.append({
            "transition_id": f"TR_{a['id']}_to_{b['id']}", "type": "SEQUENTIAL", "status": "PLANNED",
            "source": a["id"], "destination": b["id"], "source_component": a["components"][-1][0],
            "destination_component": b["components"][0][0], "return_path": None, "approved_version": None,
            "path": f"08_Transitions/01_Sequential/{a['id']}_to_{b['id']}"})
    for src, page in d["detail_links"]:
        transitions.append({
            "transition_id": f"TR_{src}_to_{page}", "type": "INTERACTIVE_DETAIL", "status": "PLANNED",
            "source": src, "destination": page, "destination_name": d["page_names"][page], "source_component": src,
            "destination_component": d["page_entry_components"][page],
            "return_path": {"returns_to": src, "retain_source_context": True, "status": "PLANNED"},
            "approved_version": None, "path": f"08_Transitions/02_Interactive/{src}_to_{page}"})

    materials = []
    for fam in d["materials"]:
        for item in fam["items"]:
            materials.append({"material_id": f"MAT_{MAT_PREFIX[fam['dir']]}_{item}", "name": item.replace("_", " "),
                              "family": fam["dir"][3:], "status": "PLANNED", "version": None, "blender_material": None,
                              "textures": [], "approved": False, "path": f"04_Material_Library/{fam['dir']}/{item}"})
    return assets, components, lcgs, transitions, materials


def merge_registry(path, key, records, meta, w):
    """Add records whose ID is not yet registered; keep existing entries untouched."""
    reg = mp.read_json(path) or {"_meta": meta, key: []}
    ids = {r[key[:-1] + "_id"] for r in reg[key]}
    added = [r for r in records if r[key[:-1] + "_id"] not in ids]
    reg[key].extend(copy.deepcopy(added))
    if added or not path.exists():
        if not w.dry_run:
            mp.write_json(path, reg)
    return reg


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    w = mp.Writer(a.dry_run)
    d = mp.load_definition()
    assets, components, lcgs, transitions, materials = build_records(d)
    meta = lambda what: {"description": what, "generated_by": "09_Automation/01_Project/initialize_project.py",
                         "status_values": d["status_values"]}

    for top, subdirs in STATIC_TREES.items():
        w.tree(mp.ROOT / top, subdirs)

    # Registries (merge by ID; progress preserved)
    areg = merge_registry(mp.REG / "asset_registry.json", "assets", assets, meta("Shared asset inventory"), w)
    creg = merge_registry(mp.REG / "component_registry.json", "components", components, meta("42 content components in narrative order"), w)
    lreg = merge_registry(mp.REG / "lcg_registry.json", "lcgs", lcgs, meta("Nine logical component groups"), w)
    treg = merge_registry(mp.REG / "transition_registry.json", "transitions", transitions, meta("Sequential and interactive transitions"), w)
    merge_registry(mp.REG / "material_registry.json", "materials", materials, meta("Shared material library"), w)
    for name, key in (("texture_registry", "textures"), ("camera_registry", "cameras"), ("animation_registry", "animations")):
        w.file(mp.REG / f"{name}.json", {"_meta": meta(f"{key} registry"), key: []})

    # Asset folders
    w.tree(mp.ASSET_LIB / "_Asset_Template", mp.ASSET_DIRS, mp.asset_files(
        {"asset_id": "{{ASSET_ID}}", "name": "{{ASSET_NAME}}", "category": "{{CATEGORY}}", "status": "PLANNED"}))
    for r in areg["assets"]:
        w.tree(mp.ROOT / r["path"], mp.ASSET_DIRS, mp.asset_files(
            dict(r, used_by_components=[c["component_id"] for c in creg["components"] if r["asset_id"] in c["shared_assets"]])))

    # Materials
    for m in materials:
        w.mkdir(mp.ROOT / m["path"])
    w.file(mp.MATERIAL_LIB / "materials.json", {"_meta": "Library index; authoritative list is 00_Project_Management/02_Registries/material_registry.json",
                                                "materials_master_blend": None, "families": [f["dir"] for f in d["materials"]]})

    # LCGs, components, per-component scene template
    lcg_by_id = {g["id"]: g for g in d["lcgs"]}
    w.tree(mp.LCG_DIR / "_LCG_Template", ["_Group/" + x for x in mp.LCG_GROUP_DIRS], mp.lcg_files(
        {"lcg_id": "{{LCG_ID}}", "name": "{{LCG_NAME}}", "components": [], "device_ids": [], "context_asset_ids": [],
         "device_note": "{{DEVICE}}", "previous_lcg": None, "next_lcg": None}))
    tmpl_c = {"component_id": "{{COMPONENT_ID}}", "name": "{{COMPONENT_NAME}}", "lcg_id": "{{LCG_ID}}", "narrative_index": None,
              "device_id": None, "destinations": [], "shared_assets": [], "previous_component": None, "next_component": None}
    w.tree(mp.LCG_DIR / "_Component_Template", mp.COMPONENT_DIRS, mp.component_files(tmpl_c))
    w.tree(mp.LCG_DIR / "_Scene_Template", mp.SCENE_DIRS, mp.scene_files("{{SCENE_ID}}", "{{COMPONENT_ID}}", "{{SCENE_NAME}}"))
    for g in lreg["lcgs"]:
        base = mp.ROOT / g["path"]
        w.tree(base, ["_Group/" + x for x in mp.LCG_GROUP_DIRS], mp.lcg_files(g))
    for c in creg["components"]:
        base = mp.ROOT / c["path"]
        w.tree(base, mp.COMPONENT_DIRS, mp.component_files(c))
        w.tree(base / "05_Scenes" / "_Scene_Template", mp.SCENE_DIRS,
               mp.scene_files("{{SCENE_ID}}", c["component_id"], "{{SCENE_NAME}}"))

    # Master workstation
    mw = mp.MASTER
    for cp in d["checkpoint_levels"]["master_workstation"]:
        w.mkdir(mw / "10_Checkpoints" / cp)
    w.file(mw / "WORKSTATION.md", mp.md_stub("Master workstation", [
        "Authoritative physical workstation. Status: PLANNED. Must reach MW10_Final_Approval before LCG animation.",
        "Workstation_Master.blend is created by Blender (05_Blender/02_Scripts/Core/initialize_project.py) when assembly starts.",
        "Rule: component files may link from here; this file never depends on component files."]))
    w.file(mw / "workstation.json", {"id": "MASTER_WORKSTATION", "status": "PLANNED", "blender_file": None, "version": None,
                                     "assets": [], "approved": False, "checkpoints": d["checkpoint_levels"]["master_workstation"]})
    w.file(mw / "state.json", mp.state_stub("MASTER_WORKSTATION", "master_workstation"))
    for f in ("dimensions", "device_positions", "device_rotations", "placement_anchors"):
        w.file(mw / "01_Layout" / f"{f}.json", {"status": "PLANNED", "approved": False, "units": "m", "entries": {}})
    w.file(mw / "01_Layout" / "coordinate_system.json", {
        "status": "PROPOSED", "approved": False, "up_axis": "+Z", "forward_axis": "-Y (viewer looks toward +Y)", "units": "metres",
        "unit_scale": 1.0, "authoring_units_rust": "mm (Sculta units(\"mm\"))", "gltf_interchange": "Y-up, converted on import/export",
        "world_origin": "PROPOSED: desk top surface, front edge centre", "see": "00_Project_Management/01_Documentation/Coordinate_System.md"})
    for f in ("physical_connections", "cable_routes", "signal_routes", "connection_points", "connectivity_graph"):
        w.file(mw / "03_Connectivity" / f"{f}.json", {"status": "PLANNED", "entries": []})

    # Transitions
    w.tree(mp.TRANSITIONS / "_Transition_Template", mp.TRANSITION_DIRS, mp.transition_files(
        {"transition_id": "{{TRANSITION_ID}}", "type": "{{TYPE}}", "source": "{{SOURCE}}", "destination": "{{DESTINATION}}",
         "source_component": "{{SOURCE_COMPONENT}}", "destination_component": "{{DESTINATION_COMPONENT}}"}))
    for t in treg["transitions"]:
        w.tree(mp.ROOT / t["path"], mp.TRANSITION_DIRS, mp.transition_files(t))

    # Checkpoint template
    ck = mp.ROOT / "09_Automation" / "06_Checkpoint_Manager" / "_Checkpoint_Template"
    w.tree(ck, mp.CHECKPOINT_DIRS, {
        "checkpoint.json": {"checkpoint_id": "{{CHECKPOINT_ID}}", "version": "v001", "target": "{{TARGET_PATH}}", "target_kind": "{{KIND}}",
                            "created": None, "approved": False, "approved_by": None, "files": [], "large_files": []},
        "state.json": {"copied_from": "{{TARGET_PATH}}/state.json"},
        "dependency_versions.json": {"assets": {}},
        "notes.md": "# {{CHECKPOINT_ID}}\n\nNotes.\n"})

    # Dependencies
    w.file(mp.DEPS / "asset_dependencies.json", {"_meta": "depends_on = confirmed dependencies; proposed_parent = unapproved inference",
                                                 "assets": {r["asset_id"]: {"depends_on": [], "proposed_parent": r["proposed_parent"]} for r in areg["assets"]}})
    w.file(mp.DEPS / "component_dependencies.json", {"components": {c["component_id"]: {
        "shared_assets": c["shared_assets"], "continuity_from": c["previous_component"], "lcg": c["lcg_id"],
        "requires_master_workstation": "MW10_Final_Approval"} for c in creg["components"]}})
    w.file(mp.DEPS / "lcg_dependencies.json", {"lcgs": {g["lcg_id"]: {
        "previous_lcg": g["previous_lcg"], "device_ids": g["device_ids"], "requires_master_workstation": "MW10_Final_Approval"} for g in lreg["lcgs"]}})
    w.file(mp.DEPS / "transition_dependencies.json", {"transitions": {t["transition_id"]: {
        "source_component": t["source_component"], "destination_component": t["destination_component"]} for t in treg["transitions"]}})

    # Schemas, state, progress, website manifests
    write_schemas(w, d)
    write_state(w)
    write_website(w, creg, treg, areg, d)
    w.file(mp.ROOT / "02_Visual_References" / "07_Reference_Index" / "references.json", {"references": []})
    w.file(mp.ROOT / "02_Visual_References" / "07_Reference_Index" / "source_credits.json", {"credits": []})

    if not a.dry_run:
        regenerate_derived()
        mp.log_production(f"initialize_project: +{w.dirs} dirs, +{w.files} files, {w.kept} existing files kept")
    print(f"{'DRY RUN ' if a.dry_run else ''}created {w.dirs} dirs, {w.files} files; kept {w.kept} existing files")


def write_schemas(w, d):
    st = {"type": "string", "enum": d["status_values"]}
    idp = lambda pat: {"type": "string", "pattern": pat}
    nullable_str = {"type": ["string", "null"]}
    schemas = {
        "asset": {"type": "object", "required": ["asset_id", "name", "category", "status", "version", "dimensions", "approved", "path"],
                  "properties": {"asset_id": idp(r"^(ENV|CAB|HW|DEV|DSP|PER|CON|FX|COM)-\d{3}$"), "name": {"type": "string"},
                                 "status": st, "version": nullable_str, "approved": {"type": "boolean"},
                                 "dimensions": {"type": ["object", "null"]}, "path": {"type": "string"}}},
        "component": {"type": "object", "required": ["component_id", "name", "lcg_id", "status", "narrative_index", "shared_assets", "destinations", "path"],
                      "properties": {"component_id": idp(r"^P\d{2}-C\d{2}$"), "lcg_id": idp(r"^LCG0[1-9]$"), "status": st,
                                     "narrative_index": {"type": "integer", "minimum": 1}, "device_id": nullable_str,
                                     "shared_assets": {"type": "array", "items": {"type": "string"}},
                                     "destinations": {"type": "array", "items": idp(r"^P\d{2}$")}}},
        "lcg": {"type": "object", "required": ["lcg_id", "name", "status", "components", "device_assignment"],
                "properties": {"lcg_id": idp(r"^LCG0[1-9]$"), "status": st, "components": {"type": "array", "items": idp(r"^P\d{2}-C\d{2}$")},
                               "device_assignment": {"type": "string", "enum": ["CONFIRMED", "TBD"]}}},
        "transition": {"type": "object", "required": ["transition_id", "type", "status", "source", "destination", "source_component", "destination_component"],
                       "properties": {"transition_id": idp(r"^TR_.+_to_.+$"), "status": st,
                                      "type": {"type": "string", "enum": ["SEQUENTIAL", "INTERACTIVE_DETAIL", "RETURN", "INTRA_GROUP"]}}},
        "checkpoint": {"type": "object", "required": ["checkpoint_id", "version", "target", "target_kind", "created", "approved", "files"],
                       "properties": {"version": idp(r"^v\d{3}$"), "approved": {"type": "boolean"}, "files": {"type": "array"}}},
    }
    for name, s in schemas.items():
        s = dict({"$schema": "http://json-schema.org/draft-07/schema#", "title": name}, **s)
        w.file(mp.SCHEMAS / f"{name}.schema.json", s)


def write_state(w):
    w.file(mp.STATE / "project_state.json", {
        "project": "MindPROS-3D", "phase": None, "phase_note": "Not set. The project owner sets the phase explicitly.",
        "next_phase": None, "total_lcgs": 9, "total_components": 42, "approved_assets": 0, "approved_components": 0,
        "asset_production": "NOT_STARTED", "master_workstation_approved": False, "component_production": "NOT_STARTED",
        "animation_production_started": False, "final_rendering": "NOT_STARTED", "active_asset": None, "active_lcg": None,
        "active_component": None, "active_scene": None, "last_checkpoint": None,
        "next_action": "Await owner instruction (phase not set)", "updated": mp.now()})
    w.file(mp.STATE / "current_task.json", {"task": None, "status": None, "started": None, "notes": "No active task."})
    w.file(mp.STATE / "active_asset.json", {"asset_id": None})
    w.file(mp.STATE / "active_component.json", {"component_id": None, "scene_id": None})
    w.file(mp.STATE / "approved_versions.json", {"assets": {}, "components": {}, "scenes": {}, "transitions": {}, "master_workstation": None})
    w.file(mp.STATE / "pending_approvals.json", {"pending": []})
    w.file(mp.STATE / "next_steps.md", mp.md_stub("Next steps", [
        "Phase: not set (owner decides).", "", "1. Owner reviews the project foundation report.",
        "2. Owner approves the project MCP servers in Claude Code and starts the Blender add-on server.",
        "3. Owner sets the next phase."]))


def write_website(w, creg, treg, areg, d):
    web = mp.ROOT / "12_Website"
    app = Path(r"F:\mindpros\app")
    w.file(web / "website_paths.json", {"react_app": str(app), "react_app_exists_at_setup": app.is_dir(),
                                        "public_assets_dir": str(app / "public" / "cinematic"),
                                        "note": "Existing React app is referenced, never recreated. Recheck before integration."})
    w.file(web / "integration.json", {"stack": ["React", "Vite", "Tailwind CSS", "GSAP", "ScrollTrigger"], "playback": "scroll-controlled video / image sequences",
                                      "status": "PLANNED", "deploy_excludes": ["*.blend", "01_Tools", "10_Cache", "raw textures", "intermediate renders"]})
    w.file(web / "README.md", mp.md_stub("Website integration", [
        "Mappings between production exports and the existing React app (website_paths.json).",
        "Manifests in 01_Manifests are the contract the site consumes. Only optimized exports from 11_Renders/12_Web_Optimized are deployed."]))
    m = web / "01_Manifests"
    w.file(m / "components.json", {"components": [{"component_id": c["component_id"], "lcg_id": c["lcg_id"], "order": c["narrative_index"],
                                                   "sequence": None} for c in creg["components"]]})
    w.file(m / "transitions.json", {"transitions": [{"transition_id": t["transition_id"], "sequence": None} for t in treg["transitions"]]})
    w.file(m / "assets.json", {"assets": [], "note": "Only web-delivered assets (posters, sequences) are listed here."})
    w.file(m / "sequences.json", {"sequences": []})
    w.file(m / "navigation.json", {
        "detail_links": [{"source": s, "destination_page": p, "destination_name": d["page_names"][p],
                          "destination_component": d["page_entry_components"][p], "transition_id": f"TR_{s}_to_{p}",
                          "return_to_source": True} for s, p in d["detail_links"]],
        "site_wide_links": [], "ctas": [], "external_destinations": [],
        "forms": [{"component_id": "P08-C05", "name": "Talent Network Form"}, {"component_id": "P09-C04", "name": "Contact Form"}],
        "note": "Site-wide links, CTAs and external destinations are filled from the original site copy; none invented."})


def regenerate_derived():
    """Progress summaries, script registry existence flags and the dependency graph."""
    regs = {k: mp.read_json(mp.REG / f"{k}_registry.json") for k in ("asset", "component", "lcg", "transition")}
    def counts(items):
        out = {}
        for i in items:
            out[i["status"]] = out.get(i["status"], 0) + 1
        return out
    stamp = mp.now()
    for name, key, reg in (("Asset_Progress", "assets", regs["asset"]), ("Component_Progress", "components", regs["component"]),
                           ("LCG_Progress", "lcgs", regs["lcg"]), ("Transition_Progress", "transitions", regs["transition"])):
        items = reg[key]
        id_key = key[:-1] + "_id"
        mp.write_json(mp.PROGRESS / f"{name}.json", {"generated": stamp, "total": len(items), "by_status": counts(items),
                                                     "items": {i[id_key]: i["status"] for i in items}})
    ws = mp.read_json(mp.MASTER / "state.json")
    mp.write_json(mp.PROGRESS / "Workstation_Progress.json", {"generated": stamp, "status": ws["status"] if ws else None,
                                                              "checkpoints_reached": []})
    if not (mp.PROGRESS / "Rendering_Progress.json").exists():
        mp.write_json(mp.PROGRESS / "Rendering_Progress.json", {"final_rendering": "NOT_STARTED", "jobs": []})

    nodes, edges = [], []
    for a in regs["asset"]["assets"]:
        nodes.append({"id": a["asset_id"], "kind": "asset"})
        if a.get("proposed_parent"):
            edges.append({"from": a["asset_id"], "to": a["proposed_parent"], "type": "proposed_part_of"})
    nodes.append({"id": "MASTER_WORKSTATION", "kind": "workstation"})
    for g in regs["lcg"]["lcgs"]:
        nodes.append({"id": g["lcg_id"], "kind": "lcg"})
        edges.append({"from": g["lcg_id"], "to": "MASTER_WORKSTATION", "type": "requires_approved"})
        edges += [{"from": g["lcg_id"], "to": x, "type": "device"} for x in g["device_ids"]]
    for c in regs["component"]["components"]:
        nodes.append({"id": c["component_id"], "kind": "component"})
        edges.append({"from": c["component_id"], "to": c["lcg_id"], "type": "member_of"})
        edges += [{"from": c["component_id"], "to": x, "type": "uses_asset"} for x in c["shared_assets"]]
        if c["previous_component"]:
            edges.append({"from": c["component_id"], "to": c["previous_component"], "type": "continuity_from"})
    for t in regs["transition"]["transitions"]:
        nodes.append({"id": t["transition_id"], "kind": "transition"})
        edges.append({"from": t["transition_id"], "to": t["source_component"], "type": "source"})
        edges.append({"from": t["transition_id"], "to": t["destination_component"], "type": "destination"})
    mp.write_json(mp.DEPS / "dependency_graph.json", {"generated": stamp, "nodes": nodes, "edges": edges})

    sr = mp.read_json(mp.ROOT / "09_Automation" / "01_Project" / "script_catalog.json")
    if sr:
        for s in sr["scripts"]:
            s["exists"] = (mp.ROOT / s["path"]).is_file()
            via = s.get("implemented_by")
            via_ok = bool(via) and (mp.ROOT / via.split(" ")[0]).is_file()
            s["status"] = "IMPLEMENTED" if s["exists"] else ("IMPLEMENTED_ELSEWHERE" if via_ok else "PLANNED")
        sr["generated"] = stamp
        mp.write_json(mp.REG / "script_registry.json", sr)


if __name__ == "__main__":
    main()
