"""Generate the component-level React structure from the project registries.

usage: python generate_react_structure.py [--dry-run]

Reads (never writes) the component, LCG and transition registries and the
Phase 00 signal manifest, then creates for every one of the 42 components:
  1. production link   07_LCG_Production/<LCG>/<ID_Name>/11_Exports/Web/{desktop,mobile}
                       and a "web" block in that component.json (added only if missing)
  2. React component   app/src/experiences/<LCGxx-Name>/components/<ID-Name>/ (12 files)
  3. delivery assets   app/public/cinematic/<LCGxx>/<ID>/ (manifest.json, anchors.json, folders)

Existing files are never overwritten, so hand-edited components are safe to
re-run over. Only two files are regenerated each run because they are pure
projections of the registries:
  app/src/config/registry.generated.js
  12_Website/01_Manifests/react_structure_map.json
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "app"
SRC = APP / "src"
EXP = SRC / "experiences"
PUB = APP / "public" / "cinematic"
REG = ROOT / "00_Project_Management" / "02_Registries"
SIGNALS = ROOT / "06_Master_Workstation" / "03_Connectivity" / "signal_manifest.json"
MAP_OUT = ROOT / "12_Website" / "01_Manifests" / "react_structure_map.json"

# React folder names for the nine groups (owner's 2026-12-22 structure).
LCG_FOLDERS = {
    "LCG01": "LCG01-Identity", "LCG02": "LCG02-Operations", "LCG03": "LCG03-Capabilities",
    "LCG04": "LCG04-Intelligence", "LCG05": "LCG05-Products", "LCG06": "LCG06-Clients",
    "LCG07": "LCG07-Government", "LCG08": "LCG08-People", "LCG09": "LCG09-Connectivity",
}
WEB_STATUS = "PENDING"
DRY = "--dry-run" in sys.argv
created, kept = [], []


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def as_list(v):
    return v if isinstance(v, list) else str(v).split()


def pascal(name):
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[^A-Za-z0-9]+", name) if w)


def js_ident(cid):
    return "C_" + cid.replace("-", "_")


def rel(p):
    return Path(p).relative_to(ROOT).as_posix()


def write_new(path, text):
    """Create a file only if it does not exist."""
    path = Path(path)
    if path.exists():
        kept.append(rel(path))
        return
    created.append(rel(path))
    if not DRY:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def write_generated(path, text):
    path = Path(path)
    if not DRY:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    created.append(rel(path) + " (regenerated)")


def ensure_dir(path, keep=True):
    path = Path(path)
    if not DRY:
        path.mkdir(parents=True, exist_ok=True)
    if keep:
        write_new(path / ".gitkeep", "")


def js(value):
    return json.dumps(value, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------- data
def load():
    comps = read(REG / "component_registry.json")["components"]
    lcgs = read(REG / "lcg_registry.json")["lcgs"]
    trans = read(REG / "transition_registry.json")["transitions"]
    routes = read(SIGNALS)["routes"]
    by_id = {c["component_id"]: c for c in comps}
    order = sorted(comps, key=lambda c: c["narrative_index"])
    components = []
    for c in order:
        cid, lcg = c["component_id"], c["lcg_id"]
        folder = f"{cid}-{pascal(c['name'])}"
        components.append({
            "id": cid, "lcgId": lcg, "name": c["name"], "deviceId": c.get("device_id") or None,
            "narrativeIndex": c["narrative_index"], "lcgOrder": c["lcg_order"],
            "previous": c.get("previous_component"), "next": c.get("next_component"),
            "destinations": c.get("destinations", []), "productionStatus": c["status"], "webStatus": WEB_STATUS,
            "productionPath": c["path"], "reactDir": f"experiences/{LCG_FOLDERS[lcg]}/components/{folder}",
            "folder": folder, "publicDir": f"{lcg}/{cid}",
        })
    first_of_page = {}
    for c in components:
        first_of_page.setdefault(c["id"].split("-")[0], c["id"])
    groups = [{
        "id": g["lcg_id"], "name": g["name"], "folder": LCG_FOLDERS[g["lcg_id"]], "productionStatus": g["status"],
        "webStatus": WEB_STATUS, "productionPath": g["path"],
        "components": [c["id"] for c in components if c["lcgId"] == g["lcg_id"]],
    } for g in lcgs]
    pathways = []
    for r in routes:
        src = r["link_id"].rsplit("-I", 1)[0]
        page = r["destination_page"]
        dest = first_of_page.get(page)
        tr_rec = next((t for t in trans if t["source"] == src and t["destination"] == page), None)
        tr = tr_rec["transition_id"] if tr_rec else None
        pathways.append({
            "id": r["id"], "linkId": r["link_id"], "sourceComponent": src, "sourceGroup": by_id[src]["lcg_id"],
            "destinationPage": page, "destinationComponent": dest,
            "destinationGroup": by_id[dest]["lcg_id"] if dest else None,
            "label": f"{by_id[src]['name']} → {by_id[dest]['name'] if dest else page}",
            "anchors": as_list(r["anchors"]), "devices": as_list(r["devices"]), "type": r["type"],
            "entryTransform": r["entry_transform"], "transitionId": tr, "publicDir": f"transitions/{r['id']}",
            "productionPath": tr_rec["path"] if tr_rec else None,
            "webStatus": WEB_STATUS,
        })
    sequential = [{
        "id": t["transition_id"], "source": t["source"], "destination": t["destination"],
        "sourceComponent": t.get("source_component"), "destinationComponent": t.get("destination_component"),
        "publicDir": f"transitions/{t['transition_id']}", "productionPath": t["path"], "webStatus": WEB_STATUS,
    } for t in trans if t["type"] == "SEQUENTIAL"]
    return components, groups, pathways, sequential


# ---------------------------------------------------------------- templates
def comp_files(c, pathways, sequential, priority):
    cid, ident = c["id"], js_ident(c["id"])
    head = f"// {cid} · {c['name']} ({c['lcgId']})."
    pend = "// Status: PENDING. No rendered assets, content or production animation yet."
    core = "../../../../core"
    outgoing = [p["id"] for p in pathways if p["sourceComponent"] == cid]
    incoming = [p["id"] for p in pathways if p["destinationComponent"] == cid]
    seq_in = [t["id"] for t in sequential if t["destinationComponent"] == cid]
    seq_out = [t["id"] for t in sequential if t["sourceComponent"] == cid]
    config = {
        "sceneId": cid, "componentId": cid, "lcgId": c["lcgId"], "name": c["name"], "anchorId": cid,
        "status": WEB_STATUS, "deviceId": c["deviceId"], "publicDir": c["publicDir"],
        "productionPath": c["productionPath"], "fit": "smart", "focal": {"x": 0.5, "y": 0.5}, "maxCrop": 0.12,
        "loadingPriority": priority,
    }
    return {
        "index.jsx": f"""{head} Component entry point.
{pend}
import Scene from './Scene'
import Overlay from './Overlay'
import Content from './Content.jsx'
import Interactions from './Interactions'
import {{ SceneProvider }} from '{core}/rendering/SceneContext'
import {{ sceneConfig }} from './scene.config'
import styles from './styles.module.css'

export default function {ident}() {{
  return (
    <SceneProvider config={{sceneConfig}}>
      <section
        id={{sceneConfig.anchorId}}
        className={{styles.root}}
        data-component-id={{sceneConfig.componentId}}
        data-lcg-id={{sceneConfig.lcgId}}
        data-status={{sceneConfig.status}}
        aria-label={{sceneConfig.name}}
      >
        <Scene />
        <Overlay />
        <Content />
        <Interactions />
      </section>
    </SceneProvider>
  )
}}
""",
        "Scene.jsx": f"""{head} Cinematic media for this component.
// Playback, scrolling and loading come from the shared core; this file only
// passes this component's configuration in.
import SceneStage from '{core}/rendering/SceneStage'
import {{ scrollConfig }} from './scroll.config'
import {{ createAnimation }} from './animation.gsap'

export default function Scene() {{
  return <SceneStage scroll={{scrollConfig}} animation={{createAnimation}} />
}}
""",
        "Content.jsx": f"""{head} Website text for this component, from content.js.
import ContentBlocks from '../../../../components/cinematic/ContentBlocks'
import {{ content }} from './content.js'

export default function Content() {{
  return <ContentBlocks blocks={{content.blocks}} />
}}
""",
        "Overlay.jsx": f"""{head} Text overlays and visual elements over the media.
import OverlayLayer from '../../../../components/cinematic/OverlayLayer'
import {{ content }} from './content.js'

export default function Overlay() {{
  return <OverlayLayer items={{content.overlays}} />
}}
""",
        "Interactions.jsx": f"""{head} Clickable device regions.
// Buttons appear only for pathways whose transition and destination are
// rendered; until then this renders nothing for visitors.
import InteractionLayer from '{core}/rendering/InteractionLayer'
import {{ transitions }} from './transitions'

export default function Interactions() {{
  return <InteractionLayer pathwayIds={{transitions.outgoingInteractive}} />
}}
""",
        "scene.config.js": f"""{head} Scene configuration.
{pend}
export const sceneConfig = {js(config)}
""",
        "animation.gsap.js": f"""{head} GSAP timeline.
{pend}
// Runs inside a scoped gsap.context owned by the shared TimelineManager, so
// everything created here is reverted when the scene unmounts.
// Arguments: {{ gsap, scope, manifest }}. Return the timeline, or null.
export function createAnimation() {{
  return null
}}
""",
        "scroll.config.js": f"""{head} ScrollTrigger behaviour.
// distance: scroll length in px or "NNNvh". null means "use the rendered
// manifest's scroll.distance", and 0 when nothing is rendered, so a pending
// scene never creates blank pinned space.
export const scrollConfig = {{
  distance: null,
  pin: true,
  scrub: true,
}}
""",
        "transitions.js": f"""{head} Incoming and outgoing navigation.
// Generated from transition_registry.json and the Phase 00 signal manifest.
export const transitions = {js({
            "incomingSequential": seq_in, "outgoingSequential": seq_out,
            "incomingInteractive": incoming, "outgoingInteractive": outgoing,
        })}
""",
        "content.js": f"""{head} Editable business content.
// Copy source: {c['productionPath']}/01_Concept/content.json
// Empty until the owner-approved copy for this component is entered here.
// blocks:   [{{ type: 'heading' | 'paragraph' | 'list', text | items }}]
// overlays: [{{ id, text, x, y }}] with x, y normalised to the rendered frame
export const content = {{
  status: 'PENDING',
  blocks: [],
  overlays: [],
}}
""",
        "styles.module.css": f"""/* {cid} · {c['name']}. Component-specific styling. */
.root {{
  position: relative;
  width: 100%;
  background: #05070b;
  overflow-x: clip;
}}
""",
        "Scene.test.jsx": f"""// {cid} · {c['name']}. Independent component test (vitest).
import {{ renderToString }} from 'react-dom/server'
import {{ describe, expect, it }} from 'vitest'
import Component from './index'
import {{ sceneConfig }} from './scene.config'

describe('{cid}', () => {{
  it('renders its own section with the registered ids', () => {{
    const html = renderToString(<Component />)
    expect(html).toContain('data-component-id="{cid}"')
    expect(html).toContain('data-lcg-id="{c['lcgId']}"')
  }})

  it('points at its own delivery folder', () => {{
    expect(sceneConfig.publicDir).toBe('{c['publicDir']}')
  }})
}})
""",
    }


def group_files(g, comps, pathways, sequential):
    ident = "Group_" + g["id"]
    mine = [c for c in comps if c["lcgId"] == g["id"]]
    lazy = "\n".join(
        f"  '{c['id']}': lazy(() => import('./components/{c['folder']}/index.jsx'))," for c in mine)
    cfg = {"lcgId": g["id"], "name": g["name"], "folder": g["folder"], "status": WEB_STATUS,
           "productionPath": g["productionPath"], "components": [c["id"] for c in mine]}
    trans = {
        "sequential": [t["id"] for t in sequential if g["id"] in (t["source"], t["destination"])],
        "interactiveOut": [p["id"] for p in pathways if p["sourceGroup"] == g["id"]],
        "interactiveIn": [p["id"] for p in pathways if p["destinationGroup"] == g["id"]],
    }
    return {
        "index.jsx": f"""// {g['id']} · {g['name']}. Logical group entry point: renders its components in order.
// Each component is lazy-loaded, so previewing one never loads the others.
import {{ lazy, Suspense, useLayoutEffect, useRef }} from 'react'
import {{ createSceneTimeline, disposeSceneTimeline }} from '../../core/animation/TimelineManager'
import {{ groupConfig }} from './group.config'
import {{ createGroupTimeline }} from './group.timeline'

const components = {{
{lazy}
}}

export default function {ident}({{ only }}) {{
  const ref = useRef(null)
  useLayoutEffect(() => {{
    createSceneTimeline(groupConfig.lcgId, ref.current, createGroupTimeline)
    return () => disposeSceneTimeline(groupConfig.lcgId)
  }}, [])
  const ids = only ? [only] : groupConfig.components
  return (
    <div ref={{ref}} data-lcg-id={{groupConfig.lcgId}} data-status={{groupConfig.status}}>
      {{ids.map((id) => {{
        const Component = components[id]
        return Component ? (
          <Suspense key={{id}} fallback={{null}}>
            <Component />
          </Suspense>
        ) : null
      }})}}
    </div>
  )
}}
""",
        "group.config.js": f"""// {g['id']} · {g['name']}. Group configuration (generated once; safe to edit).
export const groupConfig = {js(cfg)}
""",
        "group.timeline.js": f"""// {g['id']} · {g['name']}. Group-level GSAP timeline (moments that span components).
// Status: PENDING. No production animation yet.
// Runs inside a scoped gsap.context; arguments: {{ gsap, scope }}.
export function createGroupTimeline() {{
  return null
}}
""",
        "transitions/index.js": f"""// {g['id']} · {g['name']}. Transitions that enter or leave this group.
// Media plays through the shared src/transitions/TransitionPlayer.
export const groupTransitions = {js(trans)}
""",
    }


def manifest(scene_id, kind, extra):
    m = {
        "schema": "mindpros.cinematic.manifest/1", "scene_id": scene_id, "kind": kind, "status": WEB_STATUS,
        "render_status": "NOT_RENDERED", "renderer": None, "asset_version": None, "previous_versions": [],
        "poster": None, "thumbnail": None, "desktop": None, "mobile": None, "fps": 30, "duration": None,
        "scroll": {"distance": 0}, "entry_camera": None, "exit_camera": None, "transitions": [],
        "anchors": "anchors.json", "loading_priority": None, "source": None, "synced_at": None,
    }
    m.update(extra)
    return json.dumps(m, indent=1, ensure_ascii=False) + "\n"


ANCHORS = json.dumps({"status": WEB_STATUS, "space": "normalized_render", "origin": "top-left",
                      "camera": None, "anchors": []}, indent=1) + "\n"


def media_dirs(base):
    for v in ("desktop", "mobile"):
        for k in ("frames", "video"):
            ensure_dir(base / v / k)
    ensure_dir(base / "overlays")


# ---------------------------------------------------------------- main
def main():
    comps, groups, pathways, sequential = load()
    if len(comps) != 42 or len(groups) != 9 or len(pathways) != 7:
        sys.exit(f"registry mismatch: {len(comps)} components, {len(groups)} LCGs, {len(pathways)} pathways")
    priority = {c["id"]: i + 1 for i, c in enumerate(comps)}
    structure = []

    for g in groups:
        gdir = EXP / g["folder"]
        for name, text in group_files(g, comps, pathways, sequential).items():
            write_new(gdir / name, text)
        ensure_dir(gdir / "components", keep=False)

    for c in comps:
        cdir = SRC / c["reactDir"]
        for name, text in comp_files(c, pathways, sequential, priority[c["id"]]).items():
            write_new(cdir / name, text)
        pdir = PUB / c["publicDir"]
        media_dirs(pdir)
        tr = [p["id"] for p in pathways if c["id"] in (p["sourceComponent"], p["destinationComponent"])]
        tr += [t["id"] for t in sequential if c["id"] in (t["sourceComponent"], t["destinationComponent"])]
        write_new(pdir / "manifest.json", manifest(c["id"], "component", {
            "lcg_id": c["lcgId"], "component_id": c["id"], "name": c["name"], "device_id": c["deviceId"],
            "transitions": tr, "loading_priority": priority[c["id"]],
            "source": f"{c['productionPath']}/11_Exports/Web"}))
        write_new(pdir / "anchors.json", ANCHORS)
        prod = ROOT / c["productionPath"]
        for v in ("desktop", "mobile"):
            ensure_dir(prod / "11_Exports" / "Web" / v)
        cj = prod / "component.json"
        meta = read(cj)
        if "web" not in meta:
            meta["web"] = {"react_dir": f"app/src/{c['reactDir']}", "public_dir": f"app/public/cinematic/{c['publicDir']}",
                           "export_dir": f"{c['productionPath']}/11_Exports/Web", "web_status": WEB_STATUS}
            if not DRY:
                cj.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            created.append(rel(cj) + " (web link added)")
        structure.append({"component_id": c["id"], "lcg_id": c["lcgId"], "name": c["name"],
                          "production": c["productionPath"], "react": f"app/src/{c['reactDir']}",
                          "public": f"app/public/cinematic/{c['publicDir']}", "web_status": WEB_STATUS})

    for p in pathways + sequential:
        pdir = PUB / p["publicDir"]
        media_dirs(pdir)
        write_new(pdir / "manifest.json", manifest(p["id"], "transition", {
            "transition_id": p.get("transitionId", p["id"]), "transitions": [p["id"]]}))
        write_new(pdir / "anchors.json", ANCHORS)
        if p.get("productionPath"):
            for v in ("desktop", "mobile"):
                ensure_dir(ROOT / p["productionPath"] / "11_Exports" / "Web" / v)
    media_dirs(PUB / "phase00")
    for v in ("desktop", "mobile"):
        ensure_dir(ROOT / "06_Master_Workstation" / "09_Previews" / "Web" / v)

    phase00 = {"id": "PHASE00", "name": "Master workstation", "publicDir": "phase00",
               "productionPath": "06_Master_Workstation", "webStatus": "ACTIVE"}
    write_generated(SRC / "config" / "registry.generated.js", f"""// GENERATED by 09_Automation/13_Web_Integration/generate_react_structure.py.
// Do not edit by hand: change the registries and re-run the generator.
// Sources: 00_Project_Management/02_Registries/{{component,lcg,transition}}_registry.json,
//          06_Master_Workstation/03_Connectivity/signal_manifest.json

export const PHASE00 = {js(phase00)}

export const LCGS = {js(groups)}

export const COMPONENTS = {js(comps)}

// Interactive pathways S01-S07 (ids, link ids and anchors from the signal manifest).
export const PATHWAYS = {js(pathways)}

export const SEQUENTIAL_TRANSITIONS = {js(sequential)}
""")
    write_generated(MAP_OUT, json.dumps({
        "generated_by": "09_Automation/13_Web_Integration/generate_react_structure.py",
        "rule": "one component = production source + React implementation + delivery assets, same LCG and component ids",
        "components": structure,
        "phase00": {"production": "06_Master_Workstation", "export": "06_Master_Workstation/09_Previews/Web", "public": "app/public/cinematic/phase00"},
        "pathways": [{**{k: p[k] for k in ("id", "linkId", "sourceComponent", "destinationComponent", "publicDir", "productionPath")},
                      "export": f"{p['productionPath']}/11_Exports/Web"} for p in pathways],
        "sequential": [{"id": t["id"], "publicDir": t["publicDir"], "productionPath": t["productionPath"],
                        "export": f"{t['productionPath']}/11_Exports/Web"} for t in sequential],
    }, indent=1, ensure_ascii=False) + "\n")

    new = [x for x in created if not x.endswith(".gitkeep")]
    print(f"{'DRY RUN: ' if DRY else ''}{len(new)} files created or regenerated, {len([k for k in kept if not k.endswith('.gitkeep')])} existing files kept")
    print(f"components {len(comps)}, groups {len(groups)}, pathways {len(pathways)}, sequential {len(sequential)}")


if __name__ == "__main__":
    main()
