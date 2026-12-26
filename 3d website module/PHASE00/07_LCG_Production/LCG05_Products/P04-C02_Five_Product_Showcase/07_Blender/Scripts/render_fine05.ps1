# LCG05 product films for the page, finer: studio reflections (Poly Haven HDRI), soft shadows on an
# invisible floor, 1920 x 1080 at 128 samples. Then web pictures in P04-C02/film_v003, with the
# shadows at half strength. Safe to run again: finished pictures are kept.
param([int]$N = 128, [string]$Products = '0,1,2,3,4')
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
$Out = "$PSScriptRoot\..\Film\v003_fine"
$Web = 'F:\3Dassetgenerator\mindpros_web\app\public\cinematic\LCG05\P04-C02\film_v003'
New-Item -ItemType Directory -Force $Out | Out-Null
& $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film05.py" -- bare $Products $Out all 1920 1080 $N *> "$Out\fine.log"
"render exit $LASTEXITCODE"
if ($LASTEXITCODE) { exit 1 }
python "$PSScriptRoot\pack_fine05.py" $Out $Web
"pack exit $LASTEXITCODE"
