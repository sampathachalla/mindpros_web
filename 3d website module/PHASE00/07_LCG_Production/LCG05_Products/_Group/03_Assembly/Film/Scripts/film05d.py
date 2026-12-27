"""LCG05: the section films of film05c.py, improved so they sit on the page like the product films (owner, 2026-12-26:
"improved scene"). Same scenes, stories and lengths; changed here only:
  - light of the product films (P04-C02 film05.py, bare): the photo studio for what metal, glass and screens reflect,
    and the table as a shadow catcher, so every device stands on its own shadow on the page;
  - one camera angle for every film (UNI), the distance still fitted to what the film shows;
  - the floor lines a deep, clear blue instead of burnt-out white, thinner, with the pale pulse running along them.
  blender -b --factory-startup --python-exit-code 3 -P film05d.py -- NAME[,NAME] OUT all|0,30,59 SAMPLES [scale]
NAME: sol01 sol02 sol03 net (the four the page still shows). Finished pictures are kept."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film05c as C  # noqa: E402

B, F, K = C.B, C.F, C.K
UNI = ((-10, 30), (8, 31), 22, 9)       # azimuth and height angle at the start and the end, view angle, f-stop
LINE_K = .6                             # strength of a lit floor line (film05c: 1.7, which turned it white)
LINE_R = 1.1                            # its thickness in mm (film05c: 1.5)

_stage = B.stage


def stage(size, k=1., low=-14, sides=True):
    """film05b's dark studio, with the product films' reflections and a floor that keeps only the shadows."""
    _stage(size, k, low, sides)
    table = K.S.objects["table"]
    table.is_holdout = False
    table.is_shadow_catcher = True          # shows only the shadows on it; hides what is under it
    table.location.z -= low * K.MM          # its top at the devices' feet (the board is not there on the page)
    F.studio_reflections(K.S.world, .45)
    # The low lights shape the devices but throw no shadows: long shadows on the page read as dirt. Only the
    # light from above does, so every device stands on a short, soft shadow of its own.
    for o in K.S.objects:
        if o.type == "LIGHT":
            o.data.use_shadow = False
    K.card((-.3 * size, -.5 * size, 2.4 * size), (0, 0, 0), (1.1 * size, .9 * size), 2.0 *(size / 400) ** 2, (1, .97, .92), "product top")


B.stage = stage


class link(C.link):
    def __init__(self, a, b, lane, r=LINE_R, rgb=C.ACC):
        super().__init__(a, b, lane, r, rgb)

    def set(self, head, k=.55, pulse=None, rgb=None):
        B.Line.set(self, head, k * LINE_K, pulse, rgb)


C.link = link


def main():
    names, out, times, samples, *more = sys.argv[sys.argv.index("--") + 1:]
    for name in names.split(","):
        folder = Path(out) / name
        folder.mkdir(parents=True, exist_ok=True)
        (w, h), n = B.SIZE[name[:3]], B.COUNT[name[:3]]
        want = [i for i in (range(n) if times == "all" else map(int, times.split(","))) if not (folder / f"f_{i:05}.png").exists()]
        if not want:
            continue
        a = time.time()
        pose = getattr(C, name)()
        C.CAM[name] = UNI
        q = float(more[0]) if more else 1
        K.setup(int(w * q), int(h * q), int(samples))
        K.S.render.film_transparent = True
        K.S.render.image_settings.color_mode = "RGBA"
        cam = C.fitted(name, pose, w / h)
        print(f"BUILT {name} in {time.time() - a:.0f} s, {len(want)} pictures", flush=True)
        for i in want:
            a = time.time()
            pose(i / (n - 1))
            cam(i / (n - 1))
            tmp = folder / f"part_{i:05}.png"
            K.S.render.filepath = str(tmp)
            C.bpy.ops.render.render(write_still=True)
            tmp.replace(folder / f"f_{i:05}.png")
            print(f"PICTURE {name} {i} {time.time() - a:.1f} s", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
