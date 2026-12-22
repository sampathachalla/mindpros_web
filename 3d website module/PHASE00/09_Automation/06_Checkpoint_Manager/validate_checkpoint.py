"""Verify checkpoint manifests and file hashes.

usage: python validate_checkpoint.py <CHECKPOINT_VERSION_DIR> | --all
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkpoint_lib as ck  # noqa: E402
import mp_project as mp  # noqa: E402  (path added by checkpoint_lib)

if sys.argv[1:] == ["--all"]:
    dirs = [p.parent for p in mp.ROOT.glob("**/checkpoint.json")
            if "_Checkpoint_Template" not in p.parts and "10_Cache" not in p.parts]
elif len(sys.argv) == 2:
    dirs = [Path(sys.argv[1])]
else:
    sys.exit(__doc__)
bad = 0
for d in dirs:
    errs = ck.validate(d)
    bad += bool(errs)
    print(f"{'OK  ' if not errs else 'FAIL'} {d}" + ("" if not errs else ": " + "; ".join(errs[:5])))
print(f"{len(dirs)} checkpoint(s), {bad} invalid")
sys.exit(1 if bad else 0)
