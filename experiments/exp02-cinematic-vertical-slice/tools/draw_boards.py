"""Draw preproduction thumbnails with editable camera composition and blocking."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'direction'
paper, ink, wine, grey = '#eee5d3', '#272722', '#672b29', '#b2a28b'

def font(size, italic=False):
    return ImageFont.truetype(str(ROOT/'assets'/('InstrumentSerif-Italic.ttf' if italic else 'InstrumentSerif-Regular.ttf')), size)

def figure(d, x, y, s):
    def pts(v):
        return [(x+a*s,y+b*s) for a,b in v]
    d.polygon(pts([(-36,82),(-26,45),(-10,35),(-7,18),(10,18),(12,35),(29,42),(41,82)]), fill='#33312c')
    d.polygon(pts([(-13,-7),(-8,-19),(9,-19),(17,-9),(15,1),(19,7),(13,9),(9,21),(-3,21),(-9,12)]), fill='#b8a58a')
    d.polygon(pts([(-13,6),(-19,-7),(-17,-18),(-6,-26),(8,-25),(17,-17),(17,-9),(10,-11),(4,-15),(-3,-7),(-5,4)]), fill='#37342d')
    d.line(pts([(9,-3),(14,-2)]),fill=ink,width=max(1,round(s)))
    d.line(pts([(-9,32),(1,43),(11,33)]),fill=paper,width=max(1,round(2*s)))

def plate(img, box, zoom=1, tilt=0):
    x,y,w,h=box
    a=Image.new('RGB',(w,h), '#d8c9b2');d=ImageDraw.Draw(a)
    d.rectangle((6,6,w-7,h-11),fill=grey)
    for j in range(20):
        yy=8+j*(h-24)/20
        d.line((7,yy,w-8,yy+6),fill='#ab9b86')
    figure(d,w*.53,h*.34,max(w/85,h/147)*zoom)
    if tilt:
        a=a.convert('RGBA').rotate(tilt,Image.Resampling.BICUBIC,expand=True)
        img.paste(a,(x,y),a)
    else: img.paste(a,(x,y))

def room(img, face=False):
    d=ImageDraw.Draw(img);w,h=img.size
    d.rectangle((0,0,w,h),fill='#887f6e')
    d.polygon([(0,0),(w*.27,h*.22),(w*.27,h*.8),(0,h)],fill='#dad4bf')
    d.polygon([(w,0),(w*.72,h*.22),(w*.72,h*.8),(w,h)],fill='#716956')
    d.polygon([(0,h),(w*.27,h*.72),(w*.72,h*.72),(w,h)],fill='#a29680')
    for i in range(0,w+50,45):d.line((w*.51,h*.65,i,h),fill='#6d6554')
    for x in [w*.32,w*.47,w*.62]: d.rectangle((x,h*.27,x+w*.08,h*.47),outline='#47443c',width=3)
    d.rectangle((w*.12,h*.39,w*.24,h*.55),fill=ink)
    for xx in [.11,.19,.28]:d.line((w*.19,h*.51,w*xx,h*.89),fill=ink,width=3)
    figure(d,w*.62,h*.53,.8 if not face else 1.4)

def panel(i):
    img=Image.new('RGB',(370,210),wine);d=ImageDraw.Draw(img)
    if i in [0,1]:
        plate(img,(230-i*25,11-i*26,122+i*70,175+i*58),1,4-i*2)
        d.multiline_text((14-i*12,44),'The other side\nof the lens.',font=font(40-i*3),fill=paper,spacing=-7)
    elif i in [2,3,4]:
        room(img)
        if i==2:
            plate(img,(-140,-15,283,250),1.3,-5)
        if i==3:d.text((12,169),'Inside the studio',font=font(27,True),fill='white',stroke_width=1,stroke_fill=ink)
        if i==4:d.polygon([(255,0),(370,0),(370,210),(213,210)],fill=paper)
    else:
        d.rectangle((0,0,370,210),fill=paper);plate(img,(13,12,135,184))
        d.multiline_text((163,52),'Frances\nBenjamin\nJohnston',font=font(36),fill=ink,spacing=-8)
    return img

def sheet(path, title, images, labels, cols):
    rows=(len(images)+cols-1)//cols
    out=Image.new('RGB',(34+cols*390,78+rows*253),paper);d=ImageDraw.Draw(out)
    d.text((20,11),title,font=font(38),fill=ink)
    for i,(im,label) in enumerate(zip(images,labels)):
        x,y=20+390*(i%cols),72+253*(i//cols)
        out.paste(im,(x,y));d.text((x,y+213),label,font=font(21),fill=ink)
    out.save(OUT/path)

if __name__=='__main__':
    sheet('storyboard.jpg','Stillroom    /    camera study',[panel(i) for i in range(6)],['01   The sitter','02   Approach the mount','03   Pass the edge','04   The working room','05   Turn the sheet','06   The photographer'],3)
    b=Image.new('RGB',(370,210));room(b);db=ImageDraw.Draw(b)
    db.rectangle((3,0,98,210),fill='#383b39');db.text((12,155),'A room\nby ear',font=font(24),fill=paper)
    c=Image.new('RGB',(370,210),'#c2b49a');dc=ImageDraw.Draw(c)
    for i in range(6):dc.line((-10,20+i*30,270,2+i*30), fill='#897e6d',width=1)
    dc.text((10,70),'reconsider',font=font(52,True),fill=ink);dc.line((6,134,176,115),fill=wine,width=4)
    dc.polygon([(194,210),(247,124),(230,104),(235,87),(253,100),(251,60),(260,52),(269,92),(288,75),(311,89),(297,146),(273,210)],fill='#857163')
    sheet('concepts.jpg','Three ways to meet a person',[panel(0),b,c],['The reverse portrait  /  sitter to maker','A room by ear  /  sound to speaker','The annotated margin  /  mark to hand'],3)

