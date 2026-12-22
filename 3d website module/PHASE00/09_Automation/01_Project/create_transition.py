"""Register and create a return-path or intra-group transition from the transition template.

usage: python create_transition.py RETURN <SOURCE_COMPONENT> <DESTINATION_COMPONENT>
       python create_transition.py INTRA_GROUP <SOURCE_COMPONENT> <DESTINATION_COMPONENT>
Sequential and detail-link transitions are created by initialize_project.py from the brief.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mp_project as mp  # noqa: E402

FOLDER = {"RETURN": "03_Return_Paths", "INTRA_GROUP": "04_Intra_Group"}


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in FOLDER:
        sys.exit(__doc__)
    ttype, src, dst = sys.argv[1:]
    for x in (src, dst):
        if mp.find_entity(x)[0] != "component":
            sys.exit(f"{x} is not a registered component")
    if ttype == "INTRA_GROUP" and mp.find_entity(src)[3]["lcg_id"] != mp.find_entity(dst)[3]["lcg_id"]:
        sys.exit("intra-group transitions need both components in the same LCG")
    tid = f"TR_{src}_to_{dst}" + ("_RETURN" if ttype == "RETURN" else "")
    reg_path = mp.REG / "transition_registry.json"
    reg = mp.read_json(reg_path)
    if any(t["transition_id"] == tid for t in reg["transitions"]):
        sys.exit(f"{tid} already registered")
    t = {"transition_id": tid, "type": ttype, "status": "PLANNED", "source": src, "destination": dst,
         "source_component": src, "destination_component": dst, "return_path": None, "approved_version": None,
         "path": f"08_Transitions/{FOLDER[ttype]}/{src}_to_{dst}"}
    w = mp.Writer()
    w.tree(mp.ROOT / t["path"], mp.TRANSITION_DIRS, mp.transition_files(t))
    reg["transitions"].append(t)
    mp.write_json(reg_path, reg)
    deps = mp.read_json(mp.DEPS / "transition_dependencies.json")
    deps["transitions"][tid] = {"source_component": src, "destination_component": dst}
    mp.write_json(mp.DEPS / "transition_dependencies.json", deps)
    mp.log_production(f"create_transition {tid}")
    print(f"created {tid} at {t['path']}")


if __name__ == "__main__":
    main()
