from pathlib import Path
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageChops
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'redesign-p8'))
from design import command
for scene,angles in [('point',[48,0,115]),('corner',[48,0,115]),('corner_top',[0,0,0])]:
    p=ROOT/'renders'/f'{scene}.png'
    cmd=command()+['--backend','Manifold','--colorscheme','Tomorrow','--imgsize','1600,1100',
         '--autocenter','--viewall','--projection','o','--camera',
         '0,0,0,'+','.join(map(str,angles))+',500','-D',f'scene="{scene}"','-o',str(p),str(ROOT/'concept.scad')]
    r=subprocess.run(cmd,capture_output=True,text=True)
    p.with_suffix('.log').write_text(r.stdout+r.stderr)
    assert not r.returncode and 'ERROR:'not in r.stderr and'WARNING:'not in r.stderr,r.stderr
    print(p.name,flush=True)
canvas=Image.new('RGB',(2200,1370),'#fafafa');d=ImageDraw.Draw(canvas)
def font(n,bold=False):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold'if bold else'')+'.ttf',n)
def text(x,y,s,n=27,b=False,color='#25252b'):d.text((x,y),s,font=font(n,b),fill=color)
def paste(name,rect):
    im=Image.open(ROOT/'renders'/name).convert('RGB');bg=Image.new('RGB',im.size,im.getpixel((0,0)))
    mask=ImageChops.difference(im,bg).convert('L').point(lambda x:255 if x>8 else 0);bb=mask.getbbox()
    if bb:im=im.crop((max(0,bb[0]-25),max(0,bb[1]-25),min(im.width,bb[2]+25),min(im.height,bb[3]+25)))
    x,y,w,h=rect;im.thumbnail((w,h),Image.Resampling.LANCZOS)
    canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
text(65,40,'A simpler scoop for returning overflow pills',46,True)
text(65,107,'Standalone shape studies in matte black. Docking and retention omitted here.',26,color='#64646b')
text(70,188,'POINTED SPOON-LIKE SCOOP',27,True)
text(1130,188,'BROAD SCOOP WITH A ROUNDED POURING CORNER',26,True)
paste('point.png',(40,240,1020,800));paste('corner.png',(1110,240,1030,800))
d.line((1090,180,1090,1170),fill='#dddddf',width=2)
text(70,1080,'A short rounded point provides an aiming edge.',26)
text(1130,1080,'Tilt toward one corner to aim the pour.',26)
text(1130,1128,'Keeps more room for pills lying sideways.',26)
d.line((65,1220,2135,1220),fill='#dddddf',width=2)
text(65,1260,'Shape review only. Pouring performance, jar fit and the drawer interface remain untested.',27,color='#64646b')
canvas.save(ROOT/'simple-pour-shapes.png')
print('simple-pour-shapes.png',flush=True)
