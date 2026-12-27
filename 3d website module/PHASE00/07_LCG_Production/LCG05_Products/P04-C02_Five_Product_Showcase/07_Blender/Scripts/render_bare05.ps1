# LCG05 films for the page itself: the parts alone on a transparent background (no studio, table,
# board or showroom). The five product stories, then the eight section films, then the web pictures.
# Safe to run again: finished pictures are kept.
param([int]$N = 64)
$B = 'C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
$Story = "$PSScriptRoot\..\Film\v002_bare"
$Group = 'F:\mindpros\07_LCG_Production\LCG05_Products\_Group\03_Assembly\Film\Draft\v002_bare'
New-Item -ItemType Directory -Force $Story, $Group | Out-Null
& $B -b --factory-startup --python-exit-code 3 -P "$PSScriptRoot\film05.py" -- bare 0,1,2,3,4 $Story all 1280 720 $N *> "$Story\bare.log"
"stories exit $LASTEXITCODE, $((Get-ChildItem $Story -Filter f_*.png).Count) pictures of 620"
if ($LASTEXITCODE) { exit 1 }
$env:LCG05_BARE = '1'
& $B -b --factory-startup --python-exit-code 3 -P 'F:\mindpros\07_LCG_Production\LCG05_Products\_Group\03_Assembly\Film\Scripts\film05b.py' -- sol01,sol02,sol03,net,ai01,ai02,ai03,ai04 $Group all $N *> "$Group\bare.log"
"sections exit $LASTEXITCODE, $((Get-ChildItem $Group -Recurse -Filter f_*.png).Count) pictures of 690"
if ($LASTEXITCODE) { exit 1 }
python "$PSScriptRoot\pack_bare05.py" $Story $Group 'F:\3Dassetgenerator\mindpros_web\app\public\cinematic\LCG05'
"pack exit $LASTEXITCODE"
