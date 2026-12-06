"""Assemble before/after comparisons from captured browser pixels."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

root=Path(__file__).resolve().parents[1]
evidence=root/'evidence'
font=lambda size:ImageFont.truetype(str(root/'assets'/'InstrumentSerif-Regular.ttf'),size)

sheet=Image.new('RGB',(1020,876),'#eee8db')
d=ImageDraw.Draw(sheet)
d.text((22,12),'Stillroom   /   Refinement proofs',font=font(38),fill='#332e29')
for i,(device,p,title) in enumerate([('mobile','000','Opening crop'),('mobile','051','Studio coverage'),('desktop','074','Timing the last reveal')]):
    x=[22,264,509][i]
    d.text((x,69),title,font=font(23),fill='#332e29')
    for j,run in enumerate(['first','final']):
        y=108+j*374
        with Image.open(evidence/run/f'{device}-forward-{p}.png') as im:
            size=(205,327) if device=='mobile' else (487,327)
            tile=ImageOps.contain(im,size)
            sheet.paste(tile,(x,y))
        d.text((x,y+329),'First capture' if j==0 else 'Review cut',font=font(17),fill='#655149')
sheet.save(evidence/'refinement.jpg',quality=92)

out=Image.new('RGB',(832,378),'#e8dfcd')
d=ImageDraw.Draw(out)
for i,(filename,name) in enumerate([('seated.jpg','The sitting, 1896'),('studio.jpg','The studio, c. 1900'),('camera.jpg','The photographer, c. 1950')]):
    with Image.open(root/'sources'/filename) as im:
        tile=ImageOps.contain(im,(252,302))
        out.paste(tile,(16+i*272,14))
    d.text((16+i*272,327),name,font=font(21),fill='#352b28')
out.save(evidence/'source-study.jpg',quality=92)

