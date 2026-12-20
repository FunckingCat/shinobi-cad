"""README plates composed from the current CAD renders, without stale counts."""
from PIL import Image, ImageChops, ImageDraw, ImageFont
from layout import ROOT, OUT, FONT

ink = '#162431'
red = '#ee3946'
light = '#e8eef5'


def place(name, rect):
    im = Image.open(OUT / 'views' / (name+'.png')).convert('RGB')
    mask = ImageChops.difference(im, Image.new('RGB', im.size, im.getpixel((0,0)))).convert('L').point(lambda i: min(i*16,255))
    im.putalpha(mask)
    im = im.crop(mask.getbbox())
    x,y,w,h = rect
    im.thumbnail((w,h), Image.Resampling.LANCZOS)
    page.paste(im, (x+(w-im.width)//2,y+(h-im.height)//2),im)


def text(x,y,label,size,color=ink,stroke=0):
    draw.text((x,y),label,font=ImageFont.truetype(FONT,size),anchor='lt',fill=color,stroke_width=stroke)


page = Image.new('RGB',(1800,850),ink)
draw = ImageDraw.Draw(page)
draw.ellipse((883,72,1589,778),fill='#b32235')
place('assembled',(719,39,1060,766))
text(68,85,'MECHANICAL STUDY    /    US ANSI',26,light)
text(63,246,'SHINOBI',136,light,3)
text(70,404,'CLEAR CASE',70,red,1)
text(71,566,'92 keys    /    TrackPoint    /    BLE',32,light)
draw.line((70,709,641,709),fill='#557184',width=2)
text(70,745,'PRINTED CHASSIS     +     ACRYLIC',26,light)
page.save(ROOT / 'docs/cover.png')

page = Image.new('RGB',(1800,860),light)
draw = ImageDraw.Draw(page)
for i,(title,view,caption) in enumerate([
        ('Printed chassis','chassis','Integrated guides and mounting seats'),
        ('Steel frame','seat','Six mounting screws shown in red')]):
    x = 900*i
    text(x+56,45,'0'+str(i+1)+'   /   '+title.upper(),34,ink,1)
    draw.line((x+56,109,x+840,109),fill='#b6c8d6',width=2)
    place(view,(x+39,143,822,592))
    text(x+56,783,caption,30)
page.save(ROOT / 'docs/layers.png')
