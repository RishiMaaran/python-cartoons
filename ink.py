"""Skia cel drawing in 540x960 logical coordinates; colors are RRGGBB[AA]."""
from functools import lru_cache
from math import sin,cos,pi,exp,sqrt
from pathlib import Path
from contextlib import contextmanager
import skia as sk

C=None
W,H=540,960

def bind(canvas):
    global C
    C=canvas

def clip(x): return max(0,min(1,x))
def ease(x): return 1-(1-clip(x))**3
def smooth(x):
    t=clip(x)
    return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t

@contextmanager
def at(x=0,y=0,s=1,r=0,sy=None):
    C.save(); C.translate(x,y); C.rotate(r); C.scale(s,s if sy is None else sy)
    try: yield
    finally: C.restore()

@lru_cache(4096)
def col(c):
    c=c.lstrip('#')
    if len(c)==6: return int(c,16)|0xff000000
    return int(c[6:]+c[:6],16)

def alpha(c,a): return c[:6]+f'{round(255*clip(a)):02x}'

@lru_cache(2048)
def paint(c,w=0):
    p=sk.Paint(AntiAlias=True,Color=col(c))
    if w:
        p.setStyle(sk.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
    return p

def style(c): return paint(c) if isinstance(c,str) else c

def grad(x,y,X,Y,*colors):
    return sk.Paint(AntiAlias=True,Shader=sk.GradientShader.MakeLinear([(x,y),(X,Y)],[col(k) for k in colors]))

def radial(x,y,r,*colors):
    return sk.Paint(AntiAlias=True,Shader=sk.GradientShader.MakeRadial((x,y),r,[col(k) for k in colors]))

def glow(x,y,r,c,a=.5):
    oval(x,y,r,r,radial(x,y,r,alpha(c,a),alpha(c,a*.28),alpha(c,0)))

def rect(x,y,w,h,c,r=0,edge=None,lw=2):
    b=sk.Rect.MakeXYWH(x,y,w,h)
    if c: C.drawRoundRect(b,r,r,style(c))
    if edge: C.drawRoundRect(b,r,r,paint(edge,lw))

def oval(x,y,rx,ry,c,edge=None,lw=2):
    b=sk.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)
    if c: C.drawOval(b,style(c))
    if edge: C.drawOval(b,paint(edge,lw))

def dot(x,y,r,c,edge=None,lw=2): oval(x,y,r,r,c,edge,lw)
def line(x,y,X,Y,c,w=2): C.drawLine(x,y,X,Y,paint(c,w))

def path(pts,c=None,edge=None,lw=2,close=True):
    p=sk.Path();p.moveTo(*pts[0])
    for v in pts[1:]:
        if len(v)==2: p.lineTo(*v)
        elif len(v)==4: p.quadTo(*v)
        else: p.cubicTo(*v)
    if close: p.close()
    if c: C.drawPath(p,style(c))
    if edge: C.drawPath(p,paint(edge,lw))

def stroke(pts,c,w=2): path(pts,None,c,w,False)

fonts=Path(__file__).resolve().parent/'fonts'
faces={k:sk.Typeface.MakeFromFile(str(fonts/v)) for k,v in {
    'bold':'Inter-Black.ttf','regular':'Inter-SemiBold.ttf',
    'mono':'JetBrainsMono-ExtraBold.ttf','tall':'LeagueGothic.ttf'}.items()}
@lru_cache(512)
def font(size,face='bold'):
    f=sk.Font(faces[face],size);f.setSubpixel(True);f.setHinting(sk.FontHinting.kNone);f.setLinearMetrics(True);return f

def text(txt,x,y,size,c,face='bold',align='center',edge=None,lw=2):
    f=font(size,face); st=str(txt); w=f.measureText(st)
    if align=='center': x-=w*.5
    if align=='right': x-=w
    if edge: C.drawString(st,x,y,f,paint(edge,lw))
    C.drawString(st,x,y,f,style(c))
