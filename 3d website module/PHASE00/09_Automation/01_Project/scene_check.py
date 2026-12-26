"""Start the check record of one scene (method: 00_Project_Management/01_Documentation/final_scene_checklist.md).
  python scene_check.py P01-C06_S01 "Engagement process" 240 "name of this chat"
Makes Scene_Checks/<ID>.md with the 77 techniques and the picture numbers of Set A and Set B. The same scene and picture count always give the
same numbers. An existing record is never overwritten: it means another chat has the scene. --dry prints without writing.
"""
import datetime
import pathlib
import random
import re
import sys

DOC = pathlib.Path(__file__).resolve().parents[2] / "00_Project_Management" / "01_Documentation"


def sets(scene, count):
    """One random picture from every tenth of the scene; Set B shares none with Set A. First and last are added on top."""
    if count < 30:
        sys.exit("At least 30 pictures are needed for two separate sets of 10.")
    a, b, r = [], [], random.Random(f"{scene}|{count}")
    for i in range(10):
        room = range(max(1, i * count // 10), min(count - 1, (i + 1) * count // 10))
        x, y = r.sample(room, 2)
        a.append(x)
        b.append(y)
    return a, b


def techniques():
    text = (DOC / "final_scene_checklist.md").read_text(encoding="utf-8")
    part = text.split("### Main techniques (77)")[1].split("### Use only when required")[0]
    rows, group = [], ""
    for line in part.splitlines():
        if m := re.match(r"\*\*\d+\. (.+) \(\d+\)\*\*", line):
            group = m[1]
        elif line.startswith("- [ ] "):
            rows.append((group, line[6:].strip()))
    if len(rows) != 77:
        sys.exit(f"Expected 77 techniques in the checklist, found {len(rows)}.")
    return rows


def main():
    args = [x for x in sys.argv[1:] if x != "--dry"]
    if len(args) != 4 or not re.fullmatch(r"[A-Za-z0-9_-]+", args[0]) or not args[2].isdigit():
        sys.exit(__doc__)
    scene, name, count, chat = args[0], args[1], int(args[2]), args[3]
    a, b = ([0, *s, count - 1] for s in sets(scene, count))
    nums = lambda s: ", ".join(map(str, s))
    out = [f"# {scene} {name}: scene check", "", f"- **Chat working on it:** {chat}", f"- **Started:** {datetime.date.today()}", "- **Status:** WORKING",
           f"- **Pictures in the scene:** {count} (0 to {count - 1})", f"- **Set A:** {nums(a)}", f"- **Set B:** {nums(b)}", "- **Pictures of the fixes:** ", "",
           "## Rounds", "", "| Round | Blender version | Set | Mistakes found | Fixed |", "|---|---|---|---|---|", "",
           "## Shared parts changed", "", "| Part | New version | Other scenes to check again |", "|---|---|---|", "",
           "## The 77 techniques", "", "Mark: Good, Fix, Not needed or Not checked.", "", "| No. | Group | Technique | Mark | Note |", "|---|---|---|---|---|"]
    out += [f"| {i} | {g} | {t} | Not checked | |" for i, (g, t) in enumerate(techniques(), 1)]
    text = "\n".join(out) + "\n"
    if "--dry" in sys.argv:
        return print(text)
    file = DOC / "Scene_Checks" / f"{scene}.md"
    file.parent.mkdir(exist_ok=True)
    try:
        with open(file, "x", encoding="utf-8", newline="\n") as f:
            f.write(text)
    except FileExistsError:
        sys.exit(f"TAKEN: {file} exists. Read who works on it before doing anything.")
    print("STARTED", file)


if __name__ == "__main__":
    main()