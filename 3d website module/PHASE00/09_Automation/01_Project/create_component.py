"""Create or repair the folder structure of a registered component (the 42 are fixed by the brief).

usage: python create_component.py <COMPONENT_ID>      e.g. P03-C02
New components are added by editing project_definition.json and rerunning initialize_project.py,
so the narrative order and the 42-component validation stay authoritative.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mp_project as mp  # noqa: E402


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    kind, _, _, c = mp.find_entity(sys.argv[1])
    if kind != "component":
        sys.exit(f"{sys.argv[1]} is a {kind}, not a component")
    w = mp.Writer()
    base = mp.ROOT / c["path"]
    w.tree(base, mp.COMPONENT_DIRS, mp.component_files(c))
    w.tree(base / "05_Scenes" / "_Scene_Template", mp.SCENE_DIRS, mp.scene_files("{{SCENE_ID}}", c["component_id"], "{{SCENE_NAME}}"))
    print(f"{c['component_id']}: +{w.dirs} dirs, +{w.files} files, {w.kept} kept ({c['path']})")


if __name__ == "__main__":
    main()
