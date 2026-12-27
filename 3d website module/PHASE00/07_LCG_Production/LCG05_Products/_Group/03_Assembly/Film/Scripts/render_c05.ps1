# LCG05 section films as real scenes (film05c.py): render, then web pictures in _group/film_v003.
# Safe to run again: finished pictures are kept.
param([int]$N = 64)
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
$Out = 'F:\mindpros\07_LCG_Production\LCG05_Products\_Group\03_Assembly\Film\Draft\v003_scenes'
$Web = 'F:\3Dassetgenerator\mindpros_web\app\public\cinematic\LCG05\_group\film_v003'
New-Item -ItemType Directory -Force $Out | Out-Null
python "$PSScriptRoot\ui05.py"
& $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film05c.py" -- sol01,sol02,sol03,net,ai01,ai02,ai03,ai04 $Out all $N *> "$Out\render.log"
"render exit $LASTEXITCODE, $((Get-ChildItem $Out -Recurse -Filter f_*.png).Count) pictures of 690"
if ($LASTEXITCODE) { exit 1 }
python -c @"
import sys
from pathlib import Path
from PIL import Image
src, web = Path(sys.argv[1]), Path(sys.argv[2])
n = 0
for f in sorted(src.glob('*/f_*.png')):
    d = web / f.parent.name / (f.stem + '.webp')
    if d.exists():
        continue
    d.parent.mkdir(parents=True, exist_ok=True)
    t = d.with_suffix('.part.webp')
    Image.open(f).convert('RGBA').save(t, 'WEBP', quality=82, alpha_quality=90, method=5)
    t.replace(d)
    n += 1
print('PACKED', n)
"@ $Out $Web
"pack exit $LASTEXITCODE, $((Get-ChildItem $Web -Recurse -Filter *.webp).Count) web pictures of 690"
