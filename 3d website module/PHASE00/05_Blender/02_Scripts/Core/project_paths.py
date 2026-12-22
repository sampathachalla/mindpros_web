"""Project path resolution for Blender scripts (and plain Python).

Every bpy entry script starts with:
    import sys; from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 05_Blender/02_Scripts
    from Core import project_paths as pp
"""
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]


def find_root(start=SCRIPTS):
    for p in [start, *start.parents]:
        if (p / "project.config.json").is_file():
            return p
    raise FileNotFoundError("project.config.json not found above " + str(start))


ROOT = find_root()
CONFIG = json.loads((ROOT / "project.config.json").read_text(encoding="utf-8"))
BLENDER_CONFIG = ROOT / "05_Blender" / "01_Configuration"


def path(key, *parts):
    """Project directory by project.config.json key, e.g. path('asset_library', '03_Internal_Hardware')."""
    return ROOT.joinpath(CONFIG["directories"][key], *parts)


def blender_config(name):
    return json.loads((BLENDER_CONFIG / f"{name}.json").read_text(encoding="utf-8"))


def script_args():
    """Arguments after '--' on the Blender command line."""
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def to_relative(p):
    """Blender-style relative path ('//...') is set per file by bpy; this returns a project-relative POSIX path."""
    return Path(p).resolve().relative_to(ROOT).as_posix()
