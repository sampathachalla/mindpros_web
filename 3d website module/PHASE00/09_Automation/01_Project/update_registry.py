"""Change an entity's status (registry + its folder's state.json and metadata), or set the phase.

usage:
  python update_registry.py status <ID> <STATUS> [--note TEXT] [--user-approved]
  python update_registry.py phase <PHASE> --owner-instructed [--next PHASE]
  python update_registry.py refresh            # regenerate derived progress/graph/script registry

IDs: asset (HW-001), component (P03-C02), lcg (LCG03), transition (TR_...), material (MAT_...), MASTER_WORKSTATION.
APPROVED and COMPLETED require --user-approved (only after the owner approves).
The phase is never changed unless the owner instructed it (--owner-instructed).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mp_project as mp  # noqa: E402
from initialize_project import regenerate_derived  # noqa: E402


def set_status(eid, status, note, user_approved):
    statuses = mp.load_definition()["status_values"]
    if status not in statuses:
        sys.exit(f"status must be one of {statuses}")
    if status in mp.APPROVAL_STATUSES and not user_approved:
        sys.exit(f"{status} requires --user-approved (the owner must approve first)")
    kind, reg_path, reg, entry = mp.find_entity(eid)
    old = entry.get("status")
    stamp = mp.now()
    if reg is not None:
        entry["status"] = status
        if kind in ("asset", "material"):
            entry["approved"] = status in mp.APPROVAL_STATUSES
        mp.write_json(reg_path, reg)
    folder = mp.ROOT / entry["path"]
    state = mp.read_json(folder / "state.json")
    if state is not None:
        state["status"] = status
        state["updated"] = stamp
        state["history"].append({"at": stamp, "from": old, "to": status, "note": note, "user_approved": user_approved})
        mp.write_json(folder / "state.json", state)
    meta_name = mp.ENTITY_JSON.get(kind)
    if meta_name and (folder / meta_name).is_file():
        meta = mp.read_json(folder / meta_name)
        meta["status"] = status
        if "approved" in meta:
            meta["approved"] = status in mp.APPROVAL_STATUSES
        mp.write_json(folder / meta_name, meta)
    msg = f"{eid}: {old} -> {status}" + (f" ({note})" if note else "") + (" [owner approved]" if user_approved else "")
    mp.log_production(msg)
    ch = mp.DECISIONS / "Change_History.md"
    with ch.open("a", encoding="utf-8") as f:
        f.write(f"- {stamp} {msg}\n")
    regenerate_derived()
    print(msg)


def set_phase(phase, nxt, owner):
    if not owner:
        sys.exit("phase changes require --owner-instructed: only the project owner sets the phase")
    p = mp.STATE / "project_state.json"
    st = mp.read_json(p)
    old = st.get("phase")
    st.update({"phase": phase, "next_phase": nxt, "phase_note": "Set on owner instruction", "updated": mp.now()})
    mp.write_json(p, st)
    mp.log_production(f"phase: {old} -> {phase} (owner instructed)")
    print(f"phase: {old} -> {phase}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("status"); s.add_argument("id"); s.add_argument("status")
    s.add_argument("--note", default=""); s.add_argument("--user-approved", action="store_true")
    s = sp.add_parser("phase"); s.add_argument("phase"); s.add_argument("--next", default=None)
    s.add_argument("--owner-instructed", action="store_true")
    sp.add_parser("refresh")
    a = ap.parse_args()
    if a.cmd == "status":
        set_status(a.id, a.status, a.note, a.user_approved)
    elif a.cmd == "phase":
        set_phase(a.phase, a.next, a.owner_instructed)
    else:
        regenerate_derived()
        print("derived files regenerated")


if __name__ == "__main__":
    main()
