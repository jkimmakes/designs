#!/usr/bin/env python3
"""Render actual concept meshes and compose a mechanism review sheet."""
from pathlib import Path
import sys,subprocess,json,hashlib
from PIL import Image,ImageDraw,ImageFont,ImageChops
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'redesign-p8'))
from design import command
jobs=[('removed',[67,0,110],'1600,1150'),('underside',[130,0,110],'1600,1150'),
      ('closed',[0,0,0],'1600,650'),('pressed',[0,0,0],'1600,650'),
      ('context',[35,0,305],'1600,1100')]
manifest=[]
for scene,angles,size in jobs:
    p=ROOT/'renders'/f'{scene}.png'
    cmd=command()+['--backend','Manifold','--colorscheme','Tomorrow','--imgsize',size,
        '--autocenter','--viewall','--projection','o','--camera',
        '0,0,0,'+','.join(map(str,angles))+',500','-D',f'scene="{scene}"',
        '-o',str(p),str(ROOT/'concept.scad')]
    r=subprocess.run(cmd,capture_output=True,text=True)
    p.with_suffix('.log').write_text(r.stdout+r.stderr)
    assert not r.returncode and 'ERROR:' not in r.stderr and 'WARNING:' not in r.stderr,r.stderr
    manifest.append(dict(scene=scene,file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    print(p.name,flush=True)

def font(n,bold=False):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',n)
def paste(name,box):
    im=Image.open(ROOT/'renders'/name).convert('RGB')
    bg=Image.new('RGB',im.size,im.getpixel((0,0)))
    mask=ImageChops.difference(im,bg).convert('L').point(lambda x:255 if x>8 else 0)
    b=mask.getbbox()
    if b:im=im.crop((max(0,b[0]-20),max(0,b[1]-20),min(im.width,b[2]+20),min(im.height,b[3]+20)))
    x,y,w,h=box;im.thumbnail((w,h),Image.Resampling.LANCZOS)
    canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
def text(x,y,t,n=27,bold=False,color='#28282e'):
    d.text((x,y),t,font=font(n,bold),fill=color)
canvas=Image.new('RGB',(2400,1800),'#fafafa');d=ImageDraw.Draw(canvas)
text(65,40,'Overflow drawer with integral PETG detents',49,True)
text(65,109,'Amber highlights are part of the same PETG print. Grey shows the fixed PLA case.',28,color='#626269')
d.line((1200,185,1200,1590),fill='#dddddf',width=2)
text(65,180,'REMOVED DRAWER',27,True)
paste('removed.png',(45,225,1100,780))
text(65,1020,'UNDERSIDE — TWO PROTECTED SPRING SECTIONS',25,True)
paste('underside.png',(65,1075,1070,480))
text(1260,180,'SEATED — SPRING AT REST',28,True)
paste('closed.png',(1240,245,1090,400))
text(1260,665,'Rounded bump rests inside a shallow case pocket.',26)
text(1260,735,'WITHDRAWING — SPRING FLEXES INWARD',28,True)
paste('pressed.png',(1240,810,1090,400))
# A simple arrow communicates the drawer motion in the horizontal section.
d.line((1605,1250,1385,1250),fill='#77777d',width=5)
d.polygon([(1385,1250),(1408,1236),(1408,1264)],fill='#77777d')
text(1650,1230,'Pull drawer',26)
text(1260,1305,'Approximately 0.45 mm of illustrated spring movement.',25)
text(1260,1350,'The fixed wall guides the bump back out of the pocket.',25)
text(1260,1455,'1.4 mm thick leaf / 6 mm high / rounded root',25)
text(1260,1500,'Continuous inner bowl / 30 mm usable pouring width',25)
d.line((65,1615,2335,1615),fill='#dddddf',width=2)
text(65,1655,'Concept geometry checked in seated and flexed poses. Spring force and life require a small test print.',28)
text(65,1710,'No production plates, slicing or printer upload. Complete withdrawal and printing still need verification.',25,color='#626269')
canvas.save(ROOT/'petg-detent-mockup.png')
(ROOT/'renders/manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('petg-detent-mockup.png',flush=True)
