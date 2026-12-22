"""Create a checkpoint (new vNNN folder; never overwrites).

usage: python create_checkpoint.py <TARGET_ID> <CHECKPOINT_ID> [--note TEXT] [--preview PNG ...] [--approved --approved-by NAME]
TARGET_ID: HW-001 | P03-C02 | LCG03 | TR_... | MASTER_WORKSTATION | LCG03_P03-C02_S01
CHECKPOINT_ID: A01..A08 (assets), MW01..MW10 (master), CP01..CP08 (component/scene/lcg/transition), or WIP.
--approved only after the owner has approved; the checkpoint is then made read-only.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_lib as ck  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("target")
ap.add_argument("checkpoint_id")
ap.add_argument("--note", default="")
ap.add_argument("--preview", nargs="*", default=[])
ap.add_argument("--approved", action="store_true")
ap.add_argument("--approved-by")
a = ap.parse_args()
try:
    dest, m = ck.create(a.target, a.checkpoint_id, a.note, a.preview, a.approved, a.approved_by)
except (KeyError, ValueError) as e:
    sys.exit(f"ERROR: {e}")
print(f"checkpoint {m['target_id']} {m['checkpoint_id']}/{m['version']} files={m['file_count']} approved={m['approved']} -> {dest}")
