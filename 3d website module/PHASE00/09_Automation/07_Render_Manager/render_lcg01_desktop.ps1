# LCG01 final computer pictures: 1920x1080, 128 samples. Finished pictures are skipped, so it can be started again after a stop.
$g='F:\mindpros\07_LCG_Production\LCG01_Identity'; $c='F:\mindpros\10_Cache'
$b='C:\Users\sampa\AppData\Local\Programs\Blender Foundation\Blender 5.3\blender.exe'
$h="$g\P01-C01_Hero\05_Scenes\S01_Hero\03_Blender\Scripts\hero_s01.py"
$i="$g\P02-C01_Company_Introduction\05_Scenes\S01_Company_Introduction\03_Blender\Scripts\company_s01.py"
$p="$g\P02-C02_Operating_Philosophy\05_Scenes\S01_Operating_Philosophy\03_Blender\Scripts\philosophy_s01_v002.py"
$jobs=@(
 @('philosophy first look',$p,"$c\LCG01_P02-C02_S01\final_v001\desktop",'desktop','100','128','84,194,209'),
 @('hero pc',$h,'pc',"$c\LCG01_P01-C01_S01\final_v001\desktop\pc",'desktop','100','128','0-149'),
 @('hero studio',$h,'studio',"$c\LCG01_P01-C01_S01\final_v001\desktop\studio",'desktop','100','128','0-149'),
 @('company',$i,"$c\LCG01_P02-C01_S01\final_v001\desktop",'desktop','100','128','0-149'),
 @('philosophy',$p,"$c\LCG01_P02-C02_S01\final_v001\desktop",'desktop','100','128','0-209'))
foreach($j in $jobs){
  "START $($j[0]) $(Get-Date -f HH:mm:ss)"
  $file=@(); if($j[0] -eq 'hero pc'){ $file=@('F:\mindpros\06_Master_Workstation\02_Assembly\MW_P00_Master_v051.blend') }
  $a=@('-b')+$file+@('--factory-startup','--python-exit-code','3','-P',$j[1],'--')+$j[2..($j.Count-1)]
  & $b @a | Select-String 'Traceback|Error:|out of memory' | % { "  $_" }
  "END $($j[0]) exit $LASTEXITCODE $(Get-Date -f HH:mm:ss)"
  if($LASTEXITCODE -ne 0){ exit 1 }
}
'ALL DONE'
