"""Create a cinematic scene inside a component from the scene template (never overwrites).

usage: python create_scene.py <COMPONENT_ID> <SNN> <Scene_Name>    e.g. P03-C02 S01 Introduction
Scene id becomes <LCG>_<COMPONENT>_<SNN> (e.g. LCG03_P03-C02_S01); folder 05_Scenes/SNN_Scene_Name.
The component.json and component registry 'scenes' lists are updated.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mp_project as mp  # noqa: E402


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    cid, snn, name = sys.argv[1:]
    if not re.match(r"^S\d{2}$", snn) or not re.match(r"^[A-Za-z0-9_]+$", name):
        sys.exit("scene number like S01 and name with letters/digits/underscores only")
    kind, reg_path, reg, c = mp.find_entity(cid)
    if kind != "component":
        sys.exit(f"{cid} is not a component")
    scenes_dir = mp.ROOT / c["path"] / "05_Scenes"
    if list(scenes_dir.glob(f"{snn}_*")):
        sys.exit(f"{snn} already exists in {cid}")
    scene_id = f"{c['lcg_id']}_{cid}_{snn}"
    w = mp.Writer()
    w.tree(scenes_dir / f"{snn}_{name}", mp.SCENE_DIRS, mp.scene_files(scene_id, cid, name.replace("_", " ")))
    c["scenes"] = sorted(set(c["scenes"]) | {scene_id})
    mp.write_json(reg_path, reg)
    cj = mp.ROOT / c["path"] / "component.json"
    meta = mp.read_json(cj)
    meta["scenes"] = c["scenes"]
    mp.write_json(cj, meta)
    mp.log_production(f"create_scene {scene_id} {name}")
    print(f"created {scene_id} at {mp.rel(scenes_dir / f'{snn}_{name}')}")


if __name__ == "__main__":
    main()
