"""Shared library for MindPROS-3D project automation (stdlib only).

One implementation of: project paths, safe file writes (never overwrite), template
definitions, registry I/O and a small JSON-Schema subset validator. Used by
initialize_project.py, create_*.py, update_registry.py, validate_structure.py and the
checkpoint manager. Not a bpy module (Blender scripts live in 05_Blender/02_Scripts).
"""
import datetime as dt
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                                   # project root (holds project.config.json)
DEFINITION = HERE / "project_definition.json"

PM = ROOT / "00_Project_Management"
DOCS, REG, DEPS, STATE, PROGRESS, DECISIONS, SCHEMAS, REPORTS = (
    PM / d for d in ("01_Documentation", "02_Registries", "03_Dependencies", "04_Project_State",
                     "05_Progress", "06_Decisions", "07_Schemas", "08_Reports"))
ASSET_LIB, MATERIAL_LIB = ROOT / "03_Asset_Library", ROOT / "04_Material_Library"
MASTER, LCG_DIR, TRANSITIONS = ROOT / "06_Master_Workstation", ROOT / "07_LCG_Production", ROOT / "08_Transitions"
ARCHIVE = ROOT / "13_Archive"
CHECKPOINT_STORE = ARCHIVE / "Checkpoint_Store"          # content-addressed large-file store (dedup)

APPROVAL_STATUSES = {"APPROVED", "COMPLETED"}


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def load_definition():
    return json.loads(DEFINITION.read_text(encoding="utf-8"))


def read_json(p, default=None):
    p = Path(p)
    if not p.is_file():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


class Writer:
    """Creates folders and files only when missing; counts what it did."""

    def __init__(self, dry_run=False):
        self.dry_run = dry_run
        self.dirs = self.files = self.kept = 0

    def mkdir(self, p):
        p = Path(p)
        if not p.is_dir():
            self.dirs += 1
            if not self.dry_run:
                p.mkdir(parents=True, exist_ok=True)

    def file(self, p, content):
        p = Path(p)
        if p.exists():
            self.kept += 1
            return False
        self.files += 1
        if not self.dry_run:
            p.parent.mkdir(parents=True, exist_ok=True)
            text = content if isinstance(content, str) else json.dumps(content, indent=1, ensure_ascii=False) + "\n"
            p.write_text(text, encoding="utf-8")
        return True

    def tree(self, base, dirs, files=None):
        self.mkdir(base)
        for d in dirs:
            self.mkdir(Path(base) / d)
        for name, content in (files or {}).items():
            self.file(Path(base) / name, content)


# ---------------------------------------------------------------- templates
ASSET_DIRS = [
    "01_References/Original_Product", "01_References/Technical_Drawings", "01_References/Nano_Banana", "01_References/Approved",
    "02_Sculta/Scripts", "02_Sculta/Parameters", "02_Sculta/Geometry", "02_Sculta/Exports",
    "03_Hullyeah/Scripts", "03_Hullyeah/Inspection", "03_Hullyeah/Optimized", "03_Hullyeah/UV_Maps",
    "04_Blender/Scripts", "04_Blender/Collections", "05_Materials", "06_Textures",
    "07_Rigging/BoneDry", "07_Rigging/Blender", "07_Rigging/Mechanical_Constraints",
    "08_Previews/Geometry", "08_Previews/Jolteon", "08_Previews/Eevee", "08_Previews/Cycles", "08_Previews/Contact_Sheets",
    "09_Checkpoints", "10_Approved", "11_Exports/GLB", "11_Exports/GLTF", "11_Exports/Other", "12_Logs"]
ASSET_PLANNED_FILES = ["04_Blender/Asset.blend", "04_Blender/Scripts/build_geometry.py", "04_Blender/Scripts/import_geometry.py",
                       "04_Blender/Scripts/apply_materials.py", "04_Blender/Scripts/setup_modifiers.py",
                       "04_Blender/Scripts/setup_connections.py", "04_Blender/Scripts/validate_asset.py"]

SCENE_DIRS = ["01_Storyboard", "02_References", "03_Blender/Scripts", "04_Camera", "05_Lighting", "06_Animation",
              "07_Effects", "08_Compositing", "09_Previews", "10_Checkpoints", "11_Approved", "12_Logs"]
SCENE_PLANNED_FILES = ["03_Blender/Scene.blend"] + [f"03_Blender/Scripts/{s}.py" for s in (
    "setup_scene", "setup_camera", "setup_lighting", "animate_objects", "animate_camera", "validate_scene")]

COMPONENT_DIRS = [
    "01_Concept", "02_References/Nano_Banana/Prompts", "02_References/Nano_Banana/Generated", "02_References/Nano_Banana/Approved",
    "02_References/Google_Flow/Prompts", "02_References/Google_Flow/Videos", "02_References/Google_Flow/Keyframes",
    "02_References/Additional_References", "03_Local_Assets/Sculta", "03_Local_Assets/Hullyeah", "03_Local_Assets/Blender",
    "03_Local_Assets/Exports", "04_Materials/Textures", "04_Materials/Shaders", "04_Materials/Overrides", "05_Scenes",
    "06_Animation/BoneDry", "06_Animation/Camera", "06_Animation/Objects", "06_Animation/Keyframes", "06_Animation/Effects",
    "06_Animation/Timing", "07_Blender/Scripts", "07_Blender/Collections", "07_Blender/Overrides",
    "08_Previews/Geometry", "08_Previews/Jolteon", "08_Previews/Eevee", "08_Previews/Cycles", "08_Previews/Animation",
    "08_Previews/Contact_Sheets", "09_Checkpoints", "10_Approved", "11_Exports", "12_Logs"]
COMPONENT_PLANNED_FILES = ["07_Blender/Component.blend"]

LCG_GROUP_DIRS = ["01_Concept", "02_References", "03_Assembly", "04_Cameras", "05_Lighting", "06_Animation",
                  "07_Continuity", "08_Previews", "09_Checkpoints", "10_Approved", "11_Logs"]
LCG_PLANNED_FILES = ["_Group/03_Assembly/{lcg}_Assembly.blend", "_Group/03_Assembly/assemble_group.py"]

TRANSITION_DIRS = ["01_Concept", "02_References", "03_Camera_Path", "04_Signal_Path", "05_Device_Animation",
                   "06_Effects", "07_Blender/Scripts", "08_Previews", "09_Checkpoints", "10_Approved", "11_Exports"]
TRANSITION_PLANNED_FILES = ["07_Blender/Transition.blend"]

CHECKPOINT_FILES = ["checkpoint.json", "state.json", "dependency_versions.json", "notes.md"]
CHECKPOINT_DIRS = ["source_files", "previews"]

# Where each entity keeps its checkpoints
CHECKPOINT_DIR_OF = {"asset": "09_Checkpoints", "component": "09_Checkpoints", "scene": "10_Checkpoints",
                     "transition": "09_Checkpoints", "lcg": "_Group/09_Checkpoints", "master_workstation": "10_Checkpoints"}

TRANSITION_STATE_FIELDS = ["camera_position", "camera_rotation", "focal_length_mm", "focus_distance_m", "aperture_fstop",
                           "lighting_state", "material_state", "device_activation_state", "signal_state", "simulation_state",
                           "animation_timing", "object_transforms", "environment_version", "asset_versions"]
# Field meanings: 00_Project_Management/01_Documentation/Scene_Continuity.md


def state_stub(entity_id, kind):
    return {"id": entity_id, "kind": kind, "status": "PLANNED", "current_version": None, "approved_version": None,
            "current_checkpoint": None, "updated": now(), "history": []}


def continuity_stub(entity_id, which):
    d = {"id": entity_id, "state": which, "defined": False}
    d.update({k: None for k in TRANSITION_STATE_FIELDS})
    return d


def md_stub(title, lines):
    return f"# {title}\n\n" + "\n".join(lines) + "\n"


def asset_files(a):
    aid, name = a["asset_id"], a["name"]
    return {
        "ASSET.md": md_stub(f"{aid} — {name.replace('_', ' ')}", [
            f"Category: {a['category']}", "Status: PLANNED (see state.json)", "",
            "Product model, dimensions and design are NOT approved yet. Fill in during VISUAL_ESTABLISHMENT.",
            "Registry entry: 00_Project_Management/02_Registries/asset_registry.json"]),
        "asset.json": a,
        "state.json": state_stub(aid, "asset"),
        "dimensions.json": {"asset_id": aid, "units": "mm", "approved": False, "width": None, "depth": None, "height": None,
                            "source": None, "notes": "Not determined. Do not invent; derive from verified product data."},
        "dependencies.json": {"asset_id": aid, "depends_on": [], "proposed_parent": a.get("proposed_parent"),
                              "used_by_components": a.get("used_by_components", [])},
        "connection_points.json": {"asset_id": aid, "connection_points": [], "notes": "Named anchors (CON-008 conventions) added once geometry exists."},
    }


def scene_files(scene_id, component_id, name):
    return {
        "SCENE.md": md_stub(f"{scene_id} — {name}", [f"Component: {component_id}", "Status: PLANNED"]),
        "scene.json": {"scene_id": scene_id, "component_id": component_id, "name": name, "status": "PLANNED",
                       "frame_start": None, "frame_end": None, "fps": 30, "blender_file": None, "approved_version": None},
        "state.json": state_stub(scene_id, "scene"),
        "dependencies.json": {"scene_id": scene_id, "shared_assets": [], "local_assets": [], "previous_scene": None},
        "entry_state.json": continuity_stub(scene_id, "entry"),
        "exit_state.json": continuity_stub(scene_id, "exit"),
    }


def component_files(c):
    cid = c["component_id"]
    return {
        "COMPONENT.md": md_stub(f"{cid} — {c['name']}", [
            f"LCG: {c['lcg_id']}  |  Narrative position: {c['narrative_index']} of 42", "Status: PLANNED (see state.json)",
            f"Physical device: {c['device_id'] or 'TBD'}", f"Detail-link destinations: {', '.join(c['destinations']) or 'none'}"]),
        "component.json": c,
        "state.json": state_stub(cid, "component"),
        "dependencies.json": {"component_id": cid, "shared_assets": c["shared_assets"], "previous_component": c["previous_component"],
                              "next_component": c["next_component"], "master_workstation_version": None},
        "timeline.json": {"component_id": cid, "fps": 30, "scenes": [], "total_frames": None, "scroll_mapping": None},
        "asset_references.json": {"component_id": cid, "shared": [{"asset_id": a, "version": None} for a in c["shared_assets"]], "local": []},
        "entry_state.json": continuity_stub(cid, "entry"),
        "exit_state.json": continuity_stub(cid, "exit"),
        "01_Concept/storyboard.md": md_stub(f"{cid} storyboard", ["Not started."]),
        "01_Concept/visual_direction.md": md_stub(f"{cid} visual direction", ["Not started."]),
        "01_Concept/narrative.md": md_stub(f"{cid} narrative", ["Not started. Preserve the original MindPROS website copy."]),
        "01_Concept/content.json": {"component_id": cid, "source": None, "headings": [], "paragraphs": [], "notes": "Original website copy not yet imported."},
        "01_Concept/interaction.json": {"component_id": cid, "destinations": c["destinations"], "interactions": []},
    }


def lcg_files(g):
    lid = g["lcg_id"]
    return {
        f"{lid}.md": md_stub(f"{lid} — {g['name']}", [f"Components (narrative order): {', '.join(g['components'])}",
                                                      f"Device: {g['device_note']}", "Status: PLANNED"]),
        "group.json": g,
        "state.json": state_stub(lid, "lcg"),
        "dependencies.json": {"lcg_id": lid, "requires_master_workstation": "MW10_Final_Approval",
                              "previous_lcg": g["previous_lcg"], "next_lcg": g["next_lcg"], "device_ids": g["device_ids"]},
        "timeline.json": {"lcg_id": lid, "fps": 30, "components": [{"component_id": c, "frames": None} for c in g["components"]]},
        "device_mapping.json": {"lcg_id": lid, "device_ids": g["device_ids"], "context_asset_ids": g["context_asset_ids"],
                                "assignment": "CONFIRMED" if g["device_ids"] else "TBD", "note": g["device_note"]},
    }


def transition_files(t):
    tid = t["transition_id"]
    src = continuity_stub(t["source"], "source")
    dst = continuity_stub(t["destination"], "destination")
    return {
        "TRANSITION.md": md_stub(f"{tid}", [f"Type: {t['type']}", f"From {t['source']} to {t['destination']}", "Status: PLANNED"]),
        "transition.json": t,
        "state.json": state_stub(tid, "transition"),
        "source_state.json": src,
        "destination_state.json": dst,
        "dependencies.json": {"transition_id": tid, "source": t["source"], "destination": t["destination"],
                              "requires": [t["source_component"], t["destination_component"]]},
    }


# ---------------------------------------------------------------- schema validation (subset)
TYPES = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool, "null": type(None)}


def validate(data, schema, path="$"):
    """Validate a subset of JSON Schema: type, required, properties, items, enum, pattern, minimum."""
    errors = []
    t = schema.get("type")
    if t:
        allowed = t if isinstance(t, list) else [t]
        ok = any(isinstance(data, TYPES[x]) and not (x in ("integer", "number") and isinstance(data, bool)) for x in allowed)
        if not ok:
            return [f"{path}: expected {t}, got {type(data).__name__}"]
    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: {data!r} not in {schema['enum']}")
    if isinstance(data, str) and "pattern" in schema and not re.search(schema["pattern"], data):
        errors.append(f"{path}: {data!r} does not match {schema['pattern']}")
    if isinstance(data, (int, float)) and "minimum" in schema and data < schema["minimum"]:
        errors.append(f"{path}: {data} < {schema['minimum']}")
    if isinstance(data, dict):
        for k in schema.get("required", []):
            if k not in data:
                errors.append(f"{path}: missing '{k}'")
        for k, sub in schema.get("properties", {}).items():
            if k in data:
                errors += validate(data[k], sub, f"{path}.{k}")
    if isinstance(data, list) and "items" in schema:
        for i, item in enumerate(data):
            errors += validate(item, schema["items"], f"{path}[{i}]")
    return errors


# ---------------------------------------------------------------- registry lookup
REGISTRIES = {"asset": ("asset_registry.json", "assets", "asset_id"),
              "component": ("component_registry.json", "components", "component_id"),
              "lcg": ("lcg_registry.json", "lcgs", "lcg_id"),
              "transition": ("transition_registry.json", "transitions", "transition_id"),
              "material": ("material_registry.json", "materials", "material_id")}
ENTITY_JSON = {"asset": "asset.json", "component": "component.json", "lcg": "group.json", "transition": "transition.json"}


def find_entity(entity_id):
    """Return (kind, registry_path, registry, entry) or raise KeyError. MASTER_WORKSTATION is special."""
    if entity_id == "MASTER_WORKSTATION":
        return "master_workstation", None, None, {"path": rel(MASTER), "status": (read_json(MASTER / "state.json") or {}).get("status")}
    for kind, (fname, key, idk) in REGISTRIES.items():
        reg = read_json(REG / fname)
        for e in (reg or {}).get(key, []):
            if e[idk] == entity_id:
                return kind, REG / fname, reg, e
    raise KeyError(f"unknown id {entity_id}")


def find_scene(scene_id):
    """Scene ids look like LCG03_P03-C02_S01; returns (component entry, scene folder) or raises KeyError."""
    m = re.match(r"^(LCG0[1-9])_(P\d{2}-C\d{2})_(S\d{2})$", scene_id)
    if not m:
        raise KeyError(f"bad scene id {scene_id}")
    _, _, _, comp = find_entity(m.group(2))
    for p in (ROOT / comp["path"] / "05_Scenes").glob(f"{m.group(3)}_*"):
        return comp, p
    raise KeyError(f"scene folder for {scene_id} not found")


# ---------------------------------------------------------------- logging
def log_production(message):
    p = PROGRESS / "Production_Log.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        p.write_text("# Production log\n\n", encoding="utf-8")
    with p.open("a", encoding="utf-8") as f:
        f.write(f"- {now()} {message}\n")
