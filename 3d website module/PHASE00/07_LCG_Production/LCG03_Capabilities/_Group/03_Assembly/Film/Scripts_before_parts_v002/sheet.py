import sys
from PIL import Image
from pathlib import Path
d,out,cols=Path(sys.argv[1]),sys.argv[2],int(sys.argv[3])
f=sorted(d.glob("f_*.png"))
a,b=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,10**9)
f=[p for p in f if a<=int(p.stem[2:])<b]
w,h=(int(sys.argv[6]),int(int(sys.argv[6])*9/16)) if len(sys.argv)>6 else (960,540)
im=Image.new("RGB",(cols*w,-(-len(f)//cols)*h))
for i,p in enumerate(f): im.paste(Image.open(p).convert("RGB").resize((w,h)),(i%cols*w,i//cols*h))
im.save(out,quality=88); print(len(f))
