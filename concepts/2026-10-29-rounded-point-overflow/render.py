#!/usr/bin/env python3
"""Native CAD images and a labeled review sheet for the shape study."""
from pathlib import Path
import sys, subprocess, json
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'redesign-p8'))
from design import command

jobs=[('removed',[50,0,115]),('top',[0,0,0]),('assembly',[35,0,305]),('local',[45,0,305])]
for scene,angles in jobs:
    p=ROOT/'renders'/f'{scene}.png'
    cmd=command()+['--backend','Manifold','--colorscheme','Tomorrow','--imgsize','1600,1100',
        '--autocenter','--viewall','--projection','o','--camera',
        '0,0,0,'+','.join(map(str,angles))+',500',
        '-D',f'scene="{scene}"','-o',str(p),str(ROOT/'concept.scad')]
    r=subprocess.run(cmd,capture_output=True,text=True)
    p.with_suffix('.log').write_text(r.stdout+r.stderr)
    assert not r.returncode and 'ERROR:' not in r.stderr and 'WARNING:' not in r.stderr,r.stderr
    print(p.name,flush=True)

def font(n,bold=False):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',n)
def paste_fit(canvas,name,box):
    im=Image.open(ROOT/'renders'/name).convert('RGB')
    # Crop only uniform background, preserving actual CAD pixels.
    from PIL import ImageChops
    bg=Image.new('RGB',im.size,im.getpixel((0,0)))
    mask=ImageChops.difference(im,bg).convert('L').point(lambda p:255 if p>8 else 0)
    bounds=mask.getbbox()
    if bounds: im=im.crop((max(0,bounds[0]-30),max(0,bounds[1]-30),min(im.width,bounds[2]+30),min(im.height,bounds[3]+30)))
    x,y,w,h=box;im.thumbnail((w,h),Image.Resampling.LANCZOS)
    canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))

canvas=Image.new('RGB',(2200,1580),(250,250,250));d=ImageDraw.Draw(canvas)
d.text((65,38),'Overflow drawer: rounded pouring point',fill='#18181c',font=font(45,True))
d.text((65,100),'Shape mockup | Existing organizer and drawer wall retained',fill='#56565c',font=font(25))
paste_fit(canvas,'removed.png',(45,180,1125,1150))
paste_fit(canvas,'top.png',(1240,210,850,540))
paste_fit(canvas,'assembly.png',(1210,865,940,490))
d.text((70,155),'REMOVED — CONTINUOUS CURVED BASIN',fill='#36363c',font=font(23,True))
d.text((1250,155),'TOP VIEW — SMOOTH, SYMMETRICAL TAPER',fill='#36363c',font=font(23,True))
d.text((1250,800),'IN CONTEXT — PARTLY WITHDRAWN',fill='#36363c',font=font(23,True))
d.line((1195,170,1195,1400),fill='#dddddf',width=2)
d.text((70,1440),'Broad receiving area  /  Rounded floor-to-wall transitions  /  Short, open pouring point',fill='#35353b',font=font(27))
d.text((70,1494),'Concept only. Fit, retention and pill flow have not been validated for this shape.',fill='#68686f',font=font(24))
canvas.save(ROOT/'rounded-point-overflow-mockup.png')
print('rounded-point-overflow-mockup.png',flush=True)
