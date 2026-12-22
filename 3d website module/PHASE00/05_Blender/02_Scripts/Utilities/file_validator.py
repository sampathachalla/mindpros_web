"""Validate .blend files: header check (plain Python) and, inside Blender, a real open test.

usage (plain Python): python file_validator.py PATH [PATH ...]          header check only
usage (Blender):      blender -b --factory-startup --python file_validator.py -- PATH [...]   header + open
Exit code 1 if any file is invalid.
"""
import sys
from pathlib import Path

MAGIC = (b"BLENDER", b"\x28\xb5\x2f\xfd", b"\x1f\x8b")   # plain, zstd-compressed, gzip (legacy)


def header_ok(p):
    p = Path(p)
    if not p.is_file() or p.stat().st_size < 12:
        return False
    head = p.read_bytes()[:7]
    return any(head.startswith(m) for m in MAGIC)


def open_ok(p):
    import bpy  # only inside Blender
    try:
        bpy.ops.wm.open_mainfile(filepath=str(p), load_ui=False)
        return True
    except RuntimeError:
        return False


def main(paths):
    try:
        import bpy  # noqa: F401
        in_blender = True
    except ImportError:
        in_blender = False
    files = []
    for x in paths:
        x = Path(x)
        files += sorted(x.rglob("*.blend")) if x.is_dir() else [x]
    bad = 0
    for f in files:
        ok = header_ok(f) and (open_ok(f) if in_blender else True)
        bad += not ok
        print(f"{'OK  ' if ok else 'FAIL'} {f}")
    print(f"MP_VALIDATE files={len(files)} invalid={bad} mode={'open' if in_blender else 'header'}")
    return 1 if bad else 0


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    code = main(args)
    if "bpy" not in sys.modules:
        sys.exit(code)
    elif code:
        sys.exit(code)
