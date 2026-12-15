"""Pillow-based local illustration engine and optional generative AI adapter."""
import base64
import hashlib
import io
import math
import random
from PIL import Image, ImageDraw, ImageFilter
from .catalog import COLORS

PALETTES = {
 'Adventure': ('#b5dfd7','#e5edd1','#769d88','#40766d','#f3c77d'),
 'Fantasy': ('#d6c6ef','#f7e0ef','#a39bd0','#70649d','#ffdda4'),
 'Space': ('#222950','#4a5285','#7777a3','#51567d','#f7dc9b'),
 'Animals': ('#b7dbd2','#f2e9b3','#89ad75','#466c58','#f7cc7c'),
 'Friendship': ('#f9d7bd','#fff1d1','#a7c9a5','#749e82','#f6bb6b'),
 'Mystery': ('#c4c4dc','#f6dcc0','#a29ab8','#675a89','#f8cd80'),
}

def star(d,x,y,r,color):
    pts=[]
    for i in range(8):
        a=math.pi*i/4-math.pi/2; rr=r if i%2==0 else r*.25
        pts.append((x+rr*math.cos(a),y+rr*math.sin(a)))
    d.polygon(pts,fill=color)


def tree(d,x,y,scale,leaf):
    d.rounded_rectangle((x-7*scale,y-5*scale,x+7*scale,y+65*scale),radius=5*scale,fill='#725755')
    for dx,dy,r in [(-20,-32,36),(22,-32,34),(0,-64,37)]:
        d.ellipse((x+(dx-r)*scale,y+(dy-r)*scale,x+(dx+r)*scale,y+(dy+r)*scale),fill=leaf)


def child(d,x,y,shirt,pose=0):
    # Stable character design: same hair, skin and outfit in every local scene.
    d.ellipse((x-52,y+119,x+53,y+137),fill='#55576e')
    d.rounded_rectangle((x-32,y+66,x-5,y+126),radius=10,fill='#3b4567')
    d.rounded_rectangle((x+5,y+66,x+32,y+126),radius=10,fill='#3b4567')
    d.rounded_rectangle((x-42,y+116,x-3,y+132),radius=8,fill='#e4a56e')
    d.rounded_rectangle((x+3,y+116,x+42,y+132),radius=8,fill='#e4a56e')
    d.line((x-34,y+22,x-63,y+53),fill='#a97051',width=16)
    d.line((x+34,y+22,x+62,y+(5 if pose%2 else 53)),fill='#a97051',width=16)
    d.rounded_rectangle((x-40,y+2,x+40,y+84),radius=20,fill=shirt)
    d.polygon([(x-14,y+13),(x+14,y+13),(x,y+36)],fill='#fff0c2')
    d.ellipse((x-48,y-83,x+48,y+15),fill='#ab7354')
    d.pieslice((x-54,y-91,x+54,y+6),180,360,fill='#352b39')
    d.polygon([(x-51,y-49),(x-39,y-76),(x+28,y-76),(x+9,y-41),(x-8,y-57),(x-29,y-39)],fill='#352b39')
    for a in [-18,18]: d.ellipse((x+a-4,y-37,x+a+4,y-28),fill='#30243a')
    d.arc((x-14,y-23,x+14,y-5),0,180,fill='#533448',width=3)
    d.ellipse((x-34,y-24,x-22,y-17),fill='#d98d79'); d.ellipse((x+22,y-24,x+34,y-17),fill='#d98d79')


def companion(d,x,y,theme):
    if theme=='Space':
        d.rounded_rectangle((x-30,y-42,x+30,y+18),radius=14,fill='#e5d9f5',outline='#625f8c',width=3)
        d.rounded_rectangle((x-22,y+20,x+22,y+58),radius=8,fill='#c6b5e7')
        d.line((x,y-42,x,y-61),fill='#f7dc9b',width=4); star(d,x,y-65,8,'#f7dc9b')
        for a in [-12,12]: d.ellipse((x+a-4,y-19,x+a+4,y-10),fill='#525279')
        d.arc((x-10,y-5,x+10,y+8),0,180,fill='#525279',width=2)
    else:
        fur={'Adventure':'#da9563','Fantasy':'#92b8a0','Animals':'#ead9bd','Friendship':'#d6a2c9','Mystery':'#b49acb'}[theme]
        d.ellipse((x-29,y+4,x+29,y+56),fill=fur)
        if theme=='Animals':
            for dx in [-16,16]: d.ellipse((x+dx-10,y-77,x+dx+10,y-18),fill=fur)
        else:
            for dx in [-22,22]: d.polygon([(x+dx-14,y-13),(x+dx,y-54),(x+dx+14,y-13)],fill=fur)
        d.ellipse((x-35,y-35,x+35,y+25),fill=fur)
        for a in [-13,13]: d.ellipse((x+a-3,y-13,x+a+3,y-5),fill='#3b3047')
        d.ellipse((x-5,y+1,x+5,y+7),fill='#644358')
        d.arc((x-11,y+4,x+11,y+15),0,180,fill='#644358',width=2)


def local_image(p, beat, scene=''):
    w,h=1000,660
    seed=int(hashlib.sha256(f'{p.theme}|{p.style}|{beat}|{scene}'.encode()).hexdigest()[:12],16)
    rng=random.Random(seed)
    sky,light,far,near,gold=PALETTES[p.theme]
    from PIL.ImageColor import getrgb
    a,b=getrgb(sky),getrgb(light)
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h; d.line((0,y,w,y),fill=tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3)))
    sx=785 if beat%2==0 else 210
    d.ellipse((sx-55,70,sx+55,180),fill=gold)
    for i in range(30 if p.theme=='Space' else 8):
        star(d,rng.randrange(25,975),rng.randrange(22,270),rng.randrange(4,13), '#fff2cc')
    # Soft paper-cut hills with overlapping silhouettes.
    d.polygon([(0,390),(145,220),(270,335),(440,190),(620,350),(810,200),(1000,365),(1000,660),(0,660)],fill=far)
    d.ellipse((-280,365,770,900),fill=near); d.ellipse((420,365,1350,900),fill=near)
    d.polygon([(435,660),(680,660),(580,490),(545,420),(500,490)],fill=light)
    if p.theme=='Space':
        d.ellipse((70,90,245,165),outline='#f6e6bf',width=5); d.ellipse((116,63,193,140),fill='#bb9bd3')
        for x,y,r in [(155,485,42),(830,520,60),(90,575,20)]: d.ellipse((x-r,y-r//2,x+r,y+r//2),fill=far)
        d.polygon([(835,250),(875,320),(875,400),(795,400),(795,320)],fill='#e5d9f5'); d.ellipse((820,325,850,355),fill='#666b9c')
    elif p.theme in ('Fantasy','Mystery'):
        for x,yy in [(720,285),(815,225),(910,305)]:
            d.rounded_rectangle((x-42,yy,x+42,460),radius=8,fill='#f2d7b5')
            d.polygon([(x-53,yy+5),(x,yy-76),(x+53,yy+5)],fill='#786ca1')
            d.rounded_rectangle((x-12,yy+30,x+12,yy+65),radius=10,fill=gold)
    elif p.theme=='Friendship':
        for x,yy in [(155,320),(800,290)]:
            d.rounded_rectangle((x-75,yy,x+75,465),radius=6,fill='#f5d3ad')
            d.polygon([(x-90,yy),(x,yy-68),(x+90,yy)],fill='#bc7e82'); d.rectangle((x-20,yy+60,x+20,465),fill='#906f84')
    else:
        for x,y,s in [(105,375,1.2),(245,330,.75),(900,385,1.25),(775,355,.75)]: tree(d,x,y,s,'#56816f')
    for i in range(28):
        x=rng.randrange(10,990); y=rng.randrange(500,655)
        if 380<x<710: continue
        d.line((x,y,x-3,y-14),fill='#365f57',width=3)
        d.ellipse((x-8,y-22,x+4,y-12),fill=rng.choice([gold,'#f5b3bb','#f0e4c3']))
    x=440+(beat%3-1)*42; y=453
    child(d,x,y,COLORS[p.color],beat)
    if beat!=0: companion(d,x+115,y+65,p.theme)
    if beat in (2,3,5): star(d,650,400,25,gold)
    if beat in (6,7):
        for i in range(5): star(d,350+i*75,290+(i%2)*20,12,gold)
    # Subtle texture makes the illustration feel less like flat clip art.
    if p.style=='Watercolor':
        im=im.filter(ImageFilter.GaussianBlur(.7))
        noise=Image.effect_noise((w,h),14).convert('RGB'); im=Image.blend(im,noise,.06)
    elif p.style=='Paper cut':
        noise=Image.effect_noise((w,h),10).convert('RGB'); im=Image.blend(im,noise,.035)
    out=io.BytesIO(); im.save(out,'PNG',optimize=True); return out.getvalue()


def ai_image(p, scene, client, model):
    # No real photos, child names or identifying details are included in the image prompt.
    clean=scene.replace(p.name,'the fictional child')
    prompt=(f'Wholesome illustrated picture book, {p.style} style, theme {p.theme}. '
            f'A consistent fictional child character with short dark brown hair, warm brown skin, {p.color.lower()} shirt, navy trousers and tan shoes. '
            f'Scene: {clean}. Soft colors, expressive friendly characters, joyful, age-appropriate, landscape composition, no words, no violence or scary imagery.')
    response=client.images.generate(model=model,prompt=prompt,size='1024x1024',quality='low',n=1)
    raw=base64.b64decode(response.data[0].b64_json)
    image=Image.open(io.BytesIO(raw)).convert('RGB')
    image.thumbnail((1100,1100))
    out=io.BytesIO(); image.save(out,'PNG'); return out.getvalue()
