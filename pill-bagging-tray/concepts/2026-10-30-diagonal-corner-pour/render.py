from pathlib import Path
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageChops
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'redesign-p8'))
from design import command
for scene,angles in [('top',[0,0,0]),('level',[62,0,135]),('pour',[65,0,135])]:
 p=ROOT/'renders'/f'{scene}.png'
 cmd=command()+['--backend','Manifold','--colorscheme','Tomorrow','--imgsize','1600,1200',
     '--autocenter','--viewall','--projection','o','--camera',
     '0,0,0,'+','.join(map(str,angles))+',500','-D',f'scene="{scene}"','-o',str(p),str(ROOT/'concept.scad')]
 r=subprocess.run(cmd,capture_output=True,text=True);p.with_suffix('.log').write_text(r.stdout+r.stderr)
 assert not r.returncode and 'ERROR:'not in r.stderr and'WARNING:'not in r.stderr,r.stderr
 print(p.name,flush=True)
canvas=Image.new('RGB',(2200,1460),'#fafafa');d=ImageDraw.Draw(canvas)
def font(n,b=False):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold'if b else'')+'.ttf',n)
def text(x,y,s,n=27,b=False,color='#25252b'):d.text((x,y),s,font=font(n,b),fill=color)
def paste(name,rect):
 im=Image.open(ROOT/'renders'/name).convert('RGB');bg=Image.new('RGB',im.size,im.getpixel((0,0)))
 mask=ImageChops.difference(im,bg).convert('L').point(lambda x:255 if x>8 else 0);bb=mask.getbbox()
 if bb:im=im.crop((max(0,bb[0]-25),max(0,bb[1]-25),min(im.width,bb[2]+25),min(im.height,bb[3]+25)))
 x,y,w,h=rect;im.thumbnail((w,h),Image.Resampling.LANCZOS);canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
text(65,40,'Diagonal pour through one lowered corner',46,True)
text(65,108,'Both adjacent walls blend down to the same corner. The other three corners remain higher.',26,color='#64646b')
text(70,192,'TOP VIEW — POUR AT 45° TO THE EDGES',27,True)
text(1140,192,'TILT THE DRAWER TOWARD THAT CORNER',27,True)
paste('top.png',(50,270,1020,800));paste('pour.png',(1120,245,1020,890))
d.line((1090,185,1090,1220),fill='#dddddf',width=2)
text(70,1110,'Blue arrow marks the direction; it is not a channel.',25)
text(70,1155,'About 30.6 mm across the low inner lip, diagonally.',25)
text(1140,1155,'Illustrated with a 35° tilt and a 40 mm jar opening.',25)
d.line((65,1280,2135,1280),fill='#dddddf',width=2)
text(65,1320,'Shape study only. Jar is illustrative; pouring, jar fit and the drawer interface remain untested.',26,color='#64646b')
canvas.save(ROOT/'diagonal-corner-pour.png')
print('diagonal-corner-pour.png',flush=True)
