"""Produce lightweight crops from the source scans using normalized source coordinates."""
from pathlib import Path
from PIL import Image, ImageOps
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
def develop(source, dest, box, size, warmth=False):
    with Image.open(ROOT/'sources'/source) as im:
        x,y=im.size
        view=im.convert('RGB').crop(tuple(round(n*d) for n,d in zip(box,(x,y,x,y))))
        view.thumbnail(size, Image.Resampling.LANCZOS)
        if warmth:
            view=ImageOps.colorize(ImageOps.grayscale(view),'#211e1a','#f1e9d8')
        view.save(ROOT/'assets'/dest,quality=89,method=6)
develop('seated.jpg','sitting.webp',(.19,.235,.755,.775),(1250,1500),True)
develop('studio.jpg','studio.webp',(.035,.045,.962,.95),(2300,1700))
develop('camera.jpg','camera.webp',(.057,.057,.939,.951),(1140,1400),True)
texture=np.random.default_rng(218).normal(126,35,(144,144)).clip(0,255).astype('uint8')
Image.fromarray(texture).save(ROOT/'assets'/'grain.png')

