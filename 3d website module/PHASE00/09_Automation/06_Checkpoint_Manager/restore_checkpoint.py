"""Restore one asset/scene/component/transition from a checkpoint version folder.

usage: python restore_checkpoint.py <CHECKPOINT_VERSION_DIR> [--dry-run]
Validates first, snapshots the current state as AUTO_PRE_RESTORE, then copies back only changed files.
Files that are not in the checkpoint are left in place (nothing is deleted).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_lib as ck  # noqa: E402

dry = "--dry-run" in sys.argv
args = [x for x in sys.argv[1:] if x != "--dry-run"]
if len(args) != 1:
    sys.exit(__doc__)
try:
    safety, changed = ck.restore(args[0], dry)
except ValueError as e:
    sys.exit(f"ERROR: {e}")
if dry:
    print(f"dry run: {len(changed)} file(s) would be restored: {changed[:10]}")
elif not changed:
    print("target already matches the checkpoint; nothing restored")
else:
    print(f"restored {len(changed)} file(s); previous state saved at {safety}")
