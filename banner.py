"""A night drive under an eclipse, as a looping banner. python banner.py OUT.webp WORD"""
import random
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import ink
from ink import *
from ink import sk
from avatar import LOOKS, eclipse
from lift import PLUS, bloom, fill, poly, ring, soft, within

W,H=1280,480
ROAD=392
FPS,SECONDS=20,6
K=LOOKS['ice']

def ridge(seed,base,rough,c,top=None):
    r=random.Random(seed); pts=[(-10,H)]; y=0
    for i in range(0,1300,10):
        y+=r.uniform(-rough,rough); y*=.985
        pts.append((i-10,base+y-46*sin(i/190+seed)-14*sin(i/53+seed*2)))
    pts.append((1290,H)); path(pts,c)
    if top: stroke(pts[1:-1],top,1.2)

def pagoda(x,y,s):
    c='03040c'
    with at(x,y,s):
        line(0,-262,0,-200,c,5)
        for i in range(4): oval(0,-250+i*13,9-i*.5,3,c)
        for i in range(5):
            w=46+i*13; Y=-196+i*42
            rect(-w*.55,Y,w*1.1,44,c)
            fill(poly([(-w-16,Y+7),(-w*.7,Y+3,-w*.42,Y-17),(w*.42,Y-17),(w*.7,Y+3,w+16,Y+7),(w,Y+13,0,Y+12),(-w,Y+13,-w-16,Y+7)]),c)
            stroke([(-w-16,Y+7),(-w*.7,Y+3,-w*.42,Y-17)],alpha(K['halo'],.7),1.6)
            for q in(-1,0,1):
                rect(q*w*.3-3.5,Y+20,7,13,'ffcf7a')
            bloom(0,Y+27,w*.8,'ff9d3c',.2)
        rect(-120,12,240,14,c)

def arch(cx,cy,r): return [(cx+r*cos(a*pi/16),cy-r*sin(a*pi/16)) for a in range(16,-1,-1)]
BODY=[(0,136),(4,150),(42,160)]+arch(100,162,44)+[(346,160)]+arch(390,162,45)+[(486,156),(496,140),(498,112),(504,74),(452,80),(446,98),(428,98),(334,74),(296,66),(264,68),(200,88),(110,108),(30,126)]

def car(x,lamp,glow,glint,spin):
    """The supercar from terminal-toys, nose left; 200 units down is the road."""
    s=.92
    with at(x,ROAD+12-200*s,s):
        oval(250,201,262,9,soft('000000dd',7))
        if glow:
            oval(245,190,190,20,soft(alpha('60c4ff',.75*glow),13)); bloom(245,196,250,'3f8dff',.5*glow,40)
        b=poly(BODY); fill(b,grad(0,70,0,165,'2c3f8c','131b45','060817'))
        with within(b):
            path([(0,136),(110,112),(210,93),(330,84),(470,100),(504,84),(504,60),(0,60)],alpha('7fa8ff',.22))
            if glint is not None:
                path([(glint,40),(glint+34,40),(glint-26,180),(glint-60,180)],alpha('ffffff',.32)); path([(glint+46,40),(glint+54,40),(glint-6,180),(glint-14,180)],alpha('ffffff',.24))
        path([(222,92),(282,76),(322,78),(356,100),(236,104)],grad(222,76,356,104,'9cc4ff','1b2c6a','070a1c'))
        path([(362,108),(420,100),(380,142)],'03040c'); line(150,146,344,142,'03040c',4)
        path([(448,88),(498,84),(498,98),(450,100)],'050716')
        stroke([(0,136),(30,126),(110,108),(200,88),(264,68),(296,66),(334,74),(428,98)],K['p']['rim'],2.6); stroke([(446,98),(452,80),(504,74)],K['p']['rim'],2.6)
        line(484,116,498,114,'ff3b52',5); bloom(494,115,46,'ff2b48',.6)
        for w in(100,390):
            dot(w,162,38,'04050b'); dot(w,162,27,None,'7f9be0',2.4)
            for i in range(5):
                a=spin+i*2*pi/5; line(w+cos(a)*6,162+sin(a)*6,w+cos(a)*25,162+sin(a)*25,'8fa9ea',4)
            dot(w,162,6,'cfe0ff')
        line(14,131,66,117,alpha('eaf3ff',.35+.65*lamp),5)
        if lamp:
            p=grad(20,130,-520,170,alpha('cfe2ff',.55*lamp),alpha('8fb8ff',.12*lamp),'00000000'); p.setBlendMode(PLUS)
            path([(36,122),(-560,86),(-560,206),(30,136)],p)
            bloom(28,128,90*lamp,'dcebff',.95*lamp); stroke([(-60,128),(120,128)],alpha('ffffff',.6*lamp),1.6)

def backdrop(word):
    rect(0,0,W,H,radial(572,190,780,'2f57c9','11205c','050716'))
    r=random.Random(5)
    for _ in range(150): dot(r.uniform(0,W),r.uniform(0,300),r.uniform(.5,1.7),alpha('ffffff',r.uniform(.15,.85)))
    eclipse(572,196,168,K)
    f=font(268,'tall'); f.setScaleX(.99); w=f.measureText(word)
    y=306
    C2=ink.C; C2.drawString(word,572-w/2,y,f,soft(alpha(K['halo'],.6),16)); C2.drawString(word,572-w/2,y,f,grad(0,90,0,306,'ffffff','d7e5ff','5f8cf0'))
    ridge(2,318,3.2,'0d1740',alpha(K['halo'],.35))
    ridge(7,352,4,'070c26',alpha(K['halo'],.25)); pagoda(1172,374,.92)
    r=random.Random(12)
    for i in range(64):
        x=i*21+r.uniform(-8,8); h=r.uniform(16,46)
        if 1060<x<1280: h*=.5
        path([(x-h*.24,ROAD+2),(x,ROAD-h),(x+h*.24,ROAD+2)],'03050f')
    rect(0,ROAD-6,W,10,'03050f')

def ground(img):
    """Wet road: the scene above, flipped, stretched and smeared."""
    c=ink.C; c.save(); c.clipRect(sk.Rect.MakeLTRB(0,ROAD,W,H)); rect(0,ROAD,W,H-ROAD,'04060f')
    c.save(); c.translate(0,2*ROAD+16); c.scale(1,-1)
    c.drawImageRect(img,sk.Rect.MakeWH(W,H),sk.SamplingOptions(sk.FilterMode.kLinear),sk.Paint(Alphaf=.62,ImageFilter=sk.ImageFilters.Blur(2.2,9)))
    c.restore()
    rect(0,ROAD,W,H-ROAD,grad(0,ROAD,0,H,'04060f22','04060fcc'))
    for x in range(-20,W,150): path([(x,ROAD+52),(x+74,ROAD+52),(x+68,ROAD+57),(x-10,ROAD+57)],'a9c4ff50')
    c.restore()

def frame(t,back,S):
    c=ink.C; c.drawImageRect(back,sk.Rect.MakeWH(W,H),sk.SamplingOptions(sk.FilterMode.kLinear))
    r=random.Random(8)
    for i in range(14):
        a=max(0,sin(2*pi*(t/SECONDS*(1+i%3)+r.random())))**6; x,y=r.uniform(30,1250),r.uniform(16,130); dot(x,y,1+1.6*a,alpha('ffffff',a))
    # parked first, so a still of frame 0 already has the car in it
    if t<3.2: x,v=400,0
    elif t<4.3: q=(t-3.2)/1.1; x=400-1150*q**2.4; v=q
    elif t<4.7: x,v=2000,0
    else: q=(t-4.7)/1.3; x=400+1000*(1-q)**3; v=1-q
    lamp=1.0
    if t>5.55: lamp=[.15,1,.3,1,.6,1,1,1,1,1][min(9,int((t-5.55)*20))]
    glint=(t-.8)/1.0*640-20 if .8<t<1.8 else None
    if x<1400 and x>-900:
        if v>.05:
            for i in range(9):
                y=ROAD-120+i*13; L=(120+(i*67)%180)*v; X=x+(470 if t>4.5 else 500)
                line(X,y,X+L,y,alpha('b9d3ff',.38*v),2)
        car(x,lamp,1,glint,-(x-400)/35)
    c.flush(); ground(S.makeImageSnapshot())
    c.drawRect(sk.Rect.MakeWH(W,H),sk.Paint(Shader=sk.GradientShader.MakeRadial((640,220),860,[col('00000000'),col('00000000'),col('01020acc')],[0,.74,1])))

if __name__=='__main__':
    out,word=sys.argv[1:3]
    S=sk.Surface(W,H); ink.bind(S.getCanvas()); backdrop(word); back=S.makeImageSnapshot()
    shots=[]
    for i in range(FPS*SECONDS):
        frame(i/FPS,back,S); shots.append(Image.fromarray(S.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)).convert('RGB'))
    shots[0].save(out,save_all=True,append_images=shots[1:],duration=1000//FPS,loop=0,quality=80,method=4)
    sheet=Image.new('RGB',(W,H*2))
    for j,i in enumerate((0,25,70,78,97,104,111,113)): sheet.paste(shots[i].resize((W//2,H//2)),((j%2)*W//2,(j//2)*H//2))
    if len(sys.argv)>3: sheet.save(sys.argv[3])
    print(out,Path(out).stat().st_size)
