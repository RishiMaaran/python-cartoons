"""Game show story art. draw(n,u,t,mouth) paints one full-bleed frame of shot n."""
from random import Random
import ink
from ink import *

INK='2b1031'
SKIN,SKIN2,SKIN3='c67a4a','9a4f3a','e79a62'
HAIR,HAIR2='3b1b38','70375a'
GOWN,GOWN2,GOWN3='13909a','0b6278','4fd0c8'
TAN,TAN2,TAN3='f3a868','cf7347','ffd096'
SUIT,SUIT2,SUIT3='ee4a45','ae2549','ff8a62'
GOLD,GOLD2='ffc93f','e08a22'
CREAM,CREAM2='fff3d6','e8cfa6'

# ---------------------------------------------------------------- shapes

def curve(pts,closed=True):
    """Catmull-Rom spline through pts."""
    p=sk.Path(); p.moveTo(*pts[0]); n=len(pts)
    for i in range(n if closed else n-1):
        if closed: a,b,c,d=pts[i-1],pts[i],pts[(i+1)%n],pts[(i+2)%n]
        else: a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,n-1)]
        p.cubicTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,*c)
    if closed: p.close()
    return p

def poly(pts):
    p=sk.Path(); p.moveTo(*pts[0])
    for v in pts[1:]: p.lineTo(*v)
    p.close(); return p

def cel(p,c,shade=None,rim=None,d=(-8,-6),lw=3.4,edge=INK):
    """Fill, crescent shade away from the light, rim on the lit side, ink line."""
    k=ink.C; k.drawPath(p,style(c))
    if shade or rim:
        q=sk.Path(p); q.toggleInverseFillType()
        k.save(); k.clipPath(p,sk.ClipOp.kIntersect,True)
        if shade:
            k.save(); k.translate(*d); k.drawPath(q,style(shade)); k.restore()
        if rim:
            k.translate(-d[0]*.42,-d[1]*.42); k.drawPath(q,style(rim))
        k.restore()
    if lw: k.drawPath(p,paint(edge,lw))

@contextmanager
def inside(p):
    ink.C.save(); ink.C.clipPath(p,sk.ClipOp.kIntersect,True)
    try: yield
    finally: ink.C.restore()

@contextmanager
def cam(x=270,y=400,z=1,r=0):
    with at(270,400,z,r):
        ink.C.translate(-x,-y); yield

def back(x):
    """Ease with overshoot."""
    x=clip(x)-1; return 1+2.7*x**3+1.7*x*x

def pulse(u,a,b): return smooth((u-a)/(b-a))
def blink(t,seed=0): return 0 if (t+seed)%2.7<.11 else 1

def star(x,y,r,c,n=4,inner=.22,rot=0,edge=None,lw=2):
    pts=[]
    for i in range(n*2):
        q=r if i%2==0 else r*inner; a=pi*i/n+rot-pi/2
        pts.append((x+cos(a)*q,y+sin(a)*q))
    path(pts,c,edge,lw)

# ---------------------------------------------------------------- set

def bulb(x,y,r,on=1.):
    if on>.3: glow(x,y,r*4.2,'ffb43c',.55*on)
    dot(x,y,r,'fff0b0' if on>.5 else 'c9702f',INK,1.6)
    dot(x-r*.25,y-r*.3,r*.38,'ffffff' if on>.5 else 'eda35c')

def chase(i,t,k=3): return 1. if (i-int(t*8))%k==0 else .42 if (i-int(t*8))%k==1 else .1

def bulbs(pts,t,r=6):
    for i,(x,y) in enumerate(pts): bulb(x,y,r,chase(i,t))

def frame_pts(x,y,w,h,gap):
    a=max(1,round(w/gap)); b=max(1,round(h/gap)); o=[]
    o+=[(x+w*i/a,y) for i in range(a)]+[(x+w,y+h*i/b) for i in range(b)]
    o+=[(x+w-w*i/a,y+h) for i in range(a)]+[(x,y+h-h*i/b) for i in range(b)]
    return o

def rays(cx,cy,R,n,c,rot=0):
    for i in range(n):
        a=2*pi*i/n+rot; b=a+pi/n
        path([(cx,cy),(cx+R*cos(a),cy+R*sin(a)),(cx+R*cos(b),cy+R*sin(b))],c)

def curtain(x,y,w,h,n,hi,mid,lo,sway=0,hem=True):
    f=w/n
    for i in range(n):
        X=x+i*f; s=sway*sin(i*1.3)
        p=poly([(X,y),(X+f+1,y),(X+f+1+s,y+h),(X+s,y+h)])
        ink.C.drawPath(p,grad(X,0,X+f,0,lo,mid,hi,mid,lo))
        stroke([(X,y),(X+s,y+h)],alpha(INK,.55),2)
    if hem: rect(x,y+h-16,w,16,grad(0,y+h-16,0,y+h,GOLD,GOLD2),0,INK,2)

def floor(y,a,b,line_c,n=9):
    rect(-140,y,820,1100-y,grad(0,y,0,1000,a,b))
    for i in range(-n,n+1): line(270+i*42,y,270+i*190,1090,line_c,2)
    k=0; Y=y
    while Y<1090:
        line(-140,Y,680,Y,line_c,2); k+=1; Y=y+7*k*k+10*k

def p_red():
    rect(-140,-130,820,1230,radial(270,360,720,'ffb14a','f0643c','a32146','5b1440'))
    rays(270,360,1000,16,'ffd06a38')
    for r,c in ((330,'ffcf6030'),(250,'ffdf8a34')): dot(270,360,r,c)
    rnd=Random(4)
    for y in range(-90,820,74):
        for x in range(-120,680,74):
            d=((x-270)**2+(y-360)**2)**.5
            if d>255: star(x+(37 if (y//74)%2 else 0),y,11,'ffe9a83c',4,.3)
    for x,y,r in ((58,215,46),(486,260,54),(44,520,38),(500,560,40)):
        star(x+4,y+5,r,'5b144066',8,.36); star(x,y,r,GOLD,8,.36,edge=INK,lw=2.5); dot(x,y,r*.2,'fff6d0',INK,2)
    for s,x in ((1,-140),(-1,540)):
        curtain(x,-130,140 if s>0 else 140,1230,5,'e2405a','ad2150','5c1440',hem=False)
    rect(-140,770,820,330,grad(0,770,0,1000,'8d1f4d','3c0f38'),0,INK,3)

def p_teal():
    rect(-140,-130,820,1230,radial(270,330,720,'9ff0d2','30b9b5','127798','1c3a72'))
    rays(270,330,1000,18,'e8ffd82c')
    for i,r in enumerate((345,270,195)): dot(270,330,r,None,'eafbd844',10-i*2)
    for x,y,r in ((52,170,50),(494,205,42),(492,520,56),(46,500,42)):
        star(x+4,y+5,r,'1c3a7266',12,.45); star(x,y,r,'ffe27a',12,.45,edge=INK,lw=2.5); dot(x,y,r*.24,'ff7a59',INK,2)
    for x,y,a in ((140,70,20),(400,80,-30),(120,640,-20),(430,690,25)):
        with at(x,y,1,a): ink.C.drawPath(curve([(-44,10),(-20,-16),(0,-8),(22,-18),(44,10),(18,6),(0,14),(-20,6)]),style('ff9b6a88'))
    for x in (-140,520): curtain(x,-130,160,1230,5,'ff8a62','dd4157','85204f',hem=False)
    rect(-140,790,820,310,grad(0,790,0,1000,'16618a','172657'),0,INK,3)

def p_wide():
    curtain(-140,-130,820,900,17,'d93a58','a01f4c','4d103a',hem=False)
    ink.C.drawRect(sk.Rect.MakeLTRB(-140,-130,680,770),radial(270,320,560,'ffb04a77','ff704022','2b103199'))
    for i in range(6):
        x=-120+i*150
        p=curve([(x-20,-40),(x+78,96),(x+176,-40)],False); p.lineTo(x+176,-130); p.lineTo(x-20,-130); p.close()
        cel(p,'c62b52','861a48','ff7466',(-6,-12),3)
        ink.C.drawPath(curve([(x-20,-34),(x+78,102),(x+176,-34)],False),paint(GOLD2,7))
        ink.C.drawPath(curve([(x-20,-36),(x+78,99),(x+176,-36)],False),paint(GOLD,3))
    floor(760,'c4562f','4c1436','ffc46a55')
    rect(-140,750,820,14,grad(0,750,0,764,GOLD,GOLD2),0,INK,2.5)

def p_dark():
    rect(-140,-130,820,1230,radial(270,320,680,'5a3aa8','2f1f73','170f45','0c0828'))
    rays(270,300,1000,20,'8d6cff1c')
    for x in range(-120,680,64):
        rect(x,-130,46,900,grad(x,0,x+46,0,'9d7cff0a','9d7cff1e','9d7cff06'))
    floor(740,'35237e','0d0730','a18bff40')

def p_hall():
    rect(-140,-130,820,1230,grad(0,0,0,760,'ffeec2','f7cd92'))
    rect(-140,-130,820,190,grad(0,-130,0,60,'d6e8d2','f4f0d0'),0,INK,2.5)
    for x in (-40,300): 
        path([(x,-10),(x+190,-10),(x+170,34),(x+20,34)],'fffef0',INK,2.5); glow(x+95,20,170,'fff6c8',.8)
    for i,x in enumerate(range(-136,680,92)):
        c=('4f8fd0','3f79bd')[i%2]
        rect(x,120,90,640,grad(x,0,x+90,0,'74b3e4',c,'2f5ea3'),4,INK,3)
        for y in (150,164,178): rect(x+20,y,50,6,'244a86',3)
        rect(x+66,410,10,44,'ffe08a',4,INK,2); rect(x+24,214,42,22,CREAM,3,INK,2)
        text(str(107+i),x+45,231,15,INK,'tall')
        line(x+8,130,x+8,745,'a9dcf588',4)
    rect(-140,745,820,22,'b85c40',0,INK,2.5)
    floor(767,'e9b277','b06b4d','8b4a3f55')
    path([(330,767),(620,767),(520,1090),(120,1090)],'fff7cf55')

PLATES=dict(red=p_red,teal=p_teal,wide=p_wide,dark=p_dark,hall=p_hall)

@lru_cache(16)
def plate(name,blur=0):
    s=sk.Surface(1640,2460); old=ink.C; ink.bind(s.getCanvas())
    try:
        ink.C.scale(2,2); ink.C.translate(140,130); PLATES[name]()
    finally: ink.bind(old)
    im=s.makeImageSnapshot()
    if blur:
        s=sk.Surface(1640,2460)
        s.getCanvas().drawImage(im,0,0,sk.SamplingOptions(),sk.Paint(ImageFilter=sk.ImageFilters.Blur(blur*2,blur*2,sk.TileMode.kClamp)))
        im=s.makeImageSnapshot()
    return im

def scene(name,blur=0,dx=0,dy=0,z=1.):
    with at(270+dx,400+dy,z):
        ink.C.drawImageRect(plate(name,blur),sk.Rect.MakeXYWH(-410,-530,820,1230),sk.SamplingOptions(sk.FilterMode.kLinear))

def beam(x,y,a,l,w,c,k=.3):
    with at(x,y,1,a):
        path([(-8,0),(8,0),(w,l),(-w,l)],grad(0,0,0,l,alpha(c,k),alpha(c,0)))

def lights(t,c='fff0b4',k=.28):
    beam(70,-30,-18+7*sin(t*1.1),900,130,c,k); beam(470,-30,18+7*sin(t*1.3+1),900,130,c,k)

def motes(t,c='fff3c4',n=22,seed=1):
    r=Random(seed)
    for i in range(n):
        x=r.random()*560+12*sin(t+i); y=(r.random()*960-t*(9+r.random()*16))%960
        dot(x,y,1+r.random()*2.2,alpha(c,.25+.35*(.5+.5*sin(t*2+i))))

def vignette(c='1d0628',k=.55):
    rect(-5,-5,550,970,radial(270,420,640,alpha(c,0),alpha(c,0),alpha(c,k*.45),alpha(c,k)))

def confetti(t,n=46,seed=2,speed=150):
    r=Random(seed)
    for i in range(n):
        x=r.random()*580-20; v=speed*(.6+r.random()*.8); y=(r.random()*1040+t*v)%1040-40; z=.7+r.random()
        with at(x+16*sin(t*2+i),y,z,(t*160+i*47)%360,z*(.25+.75*abs(sin(t*4+i)))):
            rect(-5,-7,10,14,('ff5b6b','ffd348','36cfc0','ffffff','ff9a4a','8f7bff')[i%6],2,alpha(INK,.6),1.2)

def bill(x,y,s,r,fl=1.):
    with at(x,y,s,r,s*fl):
        rect(-42,-21,84,42,'7fce7c',4,INK,3); rect(-35,-15,70,30,None,3,'2f7d59',2)
        dot(0,0,12,'d6f2b2','2f7d59',2); text('$',0,7,20,'2f7d59','tall')

def cash(t,n=14,seed=5,speed=190,lo=.6,hi=1.3,edge=False):
    r=Random(seed)
    for i in range(n):
        x=r.random()*560-10; x=x if not edge else x*.12 if i%2 else 540-x*.12; v=speed*(.7+r.random()*.6); y=(r.random()*1100+t*v)%1100-60; s=lo+(hi-lo)*r.random()
        bill(x+24*sin(t*2.2+i),y,s,28*sin(t*2+i*2),.45+.55*abs(cos(t*3+i)))

def bundle(x,y,s=1,r=0):
    with at(x,y,s,r):
        rect(-50,-10,100,40,'4da066',5,INK,3)
        for k in range(4): line(-48,0+k*7,48,0+k*7,'2f7d59',1.6)
        cel(poly([(-50,-10),(-38,-30),(62,-30),(50,-10)]),'93dc86','65b873',None,(-4,-3),3)
        rect(-13,-10,26,40,CREAM,0,INK,2.5); path([(-13,-10),(-1,-30),(25,-30),(13,-10)],'fffbe8',INK,2.5)

def crowd(t,y=880,c='2c0c33',rim='ff9a4a',jump=8,seed=3):
    r=Random(seed)
    for i in range(8):
        x=-10+i*80+r.random()*20; h=y+r.random()*26+jump*sin(t*7+i*1.7); q=30+r.random()*8
        k=i%4
        if k==0: dot(x,h-q*.5,q*1.25,c)
        if k==2: dot(x-q*.8,h-q*.9,q*.45,c); dot(x+q*.8,h-q*.9,q*.45,c)
        rect(x-48,h+22,96,190,c,36)
        ink.C.drawArc(sk.Rect.MakeXYWH(x-q,h-q,2*q,2*q),200,120,False,paint(rim,4)); dot(x,h,q-1,c)

# ---------------------------------------------------------------- anatomy

FINGERS=dict(
    open=[(16,-12,40,-26),(20,-5,50,-10),(20,4,50,7),(15,11,42,23),(6,-12,14,-36)],
    flat=[(18,-13,46,-14),(20,-5,53,-5),(20,4,52,4),(17,12,45,12),(8,-14,30,-28)],
    point=[(18,-13,60,-15),(6,-12,20,-37)],
    three=[(17,-12,46,-22),(20,-3,53,-4),(17,7,47,14)],
    thumb=[(16,-10,14,-40)],
    fist=[],grip=[])

def hand(x,y,ang,pose='open',flip=1,s=1.25,c=SKIN,shade=SKIN2):
    f=FINGERS[pose]; curled=pose not in ('open','flat')
    with at(x,y,s,ang,s*flip):
        rx,ry=(20,18) if curled else (18,17)
        for a in f: line(*a,INK,18.4)
        oval(17,0,rx+2.6,ry+2.6,INK)
        for a in f: line(*a,shade,13); line(a[0],a[1]-1.5*flip,a[2]-.5,a[3]-1.5*flip,c,10)
        oval(17,0,rx,ry,shade); oval(16,-2*flip,rx-2,ry-3,c)
        if curled:
            k=dict(point=(0,9),three=(12,),thumb=(-7,0,7)).get(pose,(-9,-1,7))
            for q in k: stroke([(24,q-3),(33,q-4,36,q+2)],INK,2.2)
            if pose in ('fist','grip'): stroke([(12,8),(22,14,28,6)],INK,2.4)
            if pose=='three': stroke([(8,9),(18,-1,28,6)],INK,2.4)
        else:
            stroke([(10,9),(16,0,12,-8)],shade,2.2)

def limb(sx,sy,hx,hy,bend,w1,w2,c,shade,rim):
    mx,my=(sx+hx)/2,(sy+hy)/2; dx,dy=hx-sx,hy-sy; l=sqrt(dx*dx+dy*dy) or 1
    mx+=-dy/l*bend*2; my+=dx/l*bend*2; L=[];R=[]
    for i in range(8):
        k=i/7; a,b,d=(1-k)**2,2*k*(1-k),k*k
        x,y=a*sx+b*mx+d*hx,a*sy+b*my+d*hy
        tx,ty=(1-k)*(mx-sx)+k*(hx-mx),(1-k)*(my-sy)+k*(hy-my); q=sqrt(tx*tx+ty*ty) or 1
        w=mix(w1,w2,k); L.append((x-ty/q*w,y+tx/q*w)); R.append((x+ty/q*w,y-tx/q*w))
    p=curve(L,False); r=R[::-1]; p.lineTo(*r[0])
    for i in range(len(r)-1):
        a,b,e,d=r[max(i-1,0)],r[i],r[i+1],r[min(i+2,len(r)-1)]
        p.cubicTo(b[0]+(e[0]-a[0])/6,b[1]+(e[1]-a[1])/6,e[0]-(d[0]-b[0])/6,e[1]-(d[1]-b[1])/6,*e)
    q=sqrt((mx-sx)**2+(my-sy)**2) or 1; ux,uy=(sx-mx)/q*w1*1.25,(sy-my)/q*w1*1.25
    p.cubicTo(R[0][0]+ux,R[0][1]+uy,L[0][0]+ux,L[0][1]+uy,*L[0]); p.close(); cel(p,c,shade,rim,(-6,-6))
    return atan(ty,tx)

def atan(y,x):
    from math import atan2
    return atan2(y,x)*180/pi

def eye(x,y,rx,ry,look=(0,0),lid=1.,iris='6b3a20',size=1.,skin=SKIN,shade=SKIN2,low=0.,shine=None,lash=0):
    """lid 0 closed .. 1 open; low raises the lower lid."""
    if lid<.12:
        stroke([(x-rx,y+2),(x,y+ry*.5,x+rx,y+2)],INK,4.5); return
    b=sk.Path(); b.addOval(sk.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry))
    ink.C.drawPath(b,style('fffaf0'))
    with inside(b):
        rect(x-rx,y-ry,2*rx,ry*.55,'d9c4d855')
        ix,iy=x+look[0]*rx*.45,y+look[1]*ry*.42; q=ry*.6*size
        dot(ix,iy,q,iris,INK,2.4); oval(ix,iy+q*.45,q*.62,q*.36,'e8a04a99'); dot(ix,iy,q*(.86 if shine else .52),'1d0a24')
        if shine: text(shine,ix,iy+q*.66,q*1.8,'ffe26a','tall')
        dot(ix-q*(.6 if shine else .34),iy-q*(.62 if shine else .4),q*(.2 if shine else .32),'ffffff'); dot(ix+q*.36,iy+q*.34,q*.15,'ffffff')
        if lid<1:
            Y=y-ry+(1-lid)*2*ry*.86
            path([(x-rx-3,y-ry-4),(x+rx+3,y-ry-4),(x+rx+3,Y),(x,Y+5,x-rx-3,Y)],shade,INK,3.4)
        if low:
            Y=y+ry-low*2*ry*.5; path([(x-rx-3,y+ry+4),(x+rx+3,y+ry+4),(x+rx+3,Y),(x,Y-7,x-rx-3,Y)],skin,INK,2.6)
    ink.C.drawPath(b,paint(INK,2.8))
    ink.C.drawArc(sk.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),195,150,False,paint(INK,5))
    if lash:
        for a,l in ((-.55,9),(-.2,10)): line(x+lash*rx*cos(a),y+ry*sin(a),x+lash*(rx*cos(a)+l),y+ry*sin(a)-l*.6,INK,3.6)

def lips(x,y,w,m,smile=.6,grin=False,braces=False,wob=0.):
    """Mouth m 0..1 open; grin keeps clenched teeth showing."""
    c=-smile*w*.42; h=m*w*(.95 if grin else 1.35)+(w*.42 if grin else 0)
    if h<3.5:
        if wob: stroke([(x-w,y),(x-w*.6,y-6,x-w*.3,y),(x,y+6,x+w*.3,y),(x+w*.6,y-6,x+w,y)],INK,4)
        else: stroke([(x-w,y+c),(x,y-c*1.1,x+w,y+c)],INK,4.2)
        return
    top=-c*.55
    p=sk.Path(); p.moveTo(x-w,y+c); p.quadTo(x,y+top,x+w,y+c)
    p.cubicTo(x+w*.95,y+c+h*.9,x+w*.5,y+top+h,x,y+top+h); p.cubicTo(x-w*.5,y+top+h,x-w*.95,y+c+h*.9,x-w,y+c); p.close()
    ink.C.drawPath(p,style('6d1235'))
    with inside(p):
        oval(x,y+top+h*1.02,w*.62,h*.42,'f0686f'); oval(x-w*.1,y+top+h*.92,w*.3,h*.14,'ff9a94')
        th=max(w*.34,h*.3) if not grin else max(w*.42,h*.42)
        t=sk.Path(); t.moveTo(x-w-3,y+c-4); t.quadTo(x,y+top-6,x+w+3,y+c-4); t.lineTo(x+w+3,y+c+th*.7); t.quadTo(x,y+top+th,x-w-3,y+c+th*.7); t.close()
        ink.C.drawPath(t,paint('fffdf2')); ink.C.drawPath(t,paint(INK,1.8))
        if grin and m<.18: rect(x-w,y+top+th+1,2*w,h,'f4ead8'); stroke([(x-w,y+c+th*.7),(x,y+top+th,x+w,y+c+th*.7)],INK,2.2)
        if grin or braces:
            for i in range(-3,4): line(x+i*w*.29,y+c-6,x+i*w*.27,y+top*.6+th*.92,'b9a5b5',1.5)
        if braces:
            stroke([(x-w,y+c+th*.3),(x,y+top+th*.42,x+w,y+c+th*.3)],'7e93b8',2.6)
            for i in range(-3,3):
                k=(i+.5)/3.2; Y=y+mix(top+th*.42,c+th*.3,k*k)
                rect(x+k*w-4,Y-4,8,8,'c4d8f2',2,'4c5c86',1.6)
    ink.C.drawPath(p,paint(INK,3.6))

def brow(x,y,w,tilt,c,lw,arch=6):
    stroke([(x-w,y-tilt),(x,y-arch,x+w,y+tilt)],c,lw)

def curls(L,c,shade):
    for x,y,r in L: dot(x,y,r+3,INK)
    for x,y,r in L: dot(x,y,r,c)
    for x,y,r in L: ink.C.drawArc(sk.Rect.MakeLTRB(x-r*.66,y-r*.66,x+r*.66,y+r*.66),195,95,False,paint(shade,3.4))

def mortar(dx=0,dy=0,r=0,swing=0.,turn=0.):
    with at(dx,dy,1,r):
        cel(poly([(-66,-52),(-60,-100),(60,-100),(66,-52),(34,-63),(0,-67),(-34,-63)]),GOWN2,'08455c',None,(-9,0))
        a,b,e,d=(-124,-106),(-14+turn*8,-142),(124,-112),(14+turn*8,-76)
        path([a,d,e,(e[0],e[1]+9),(d[0],d[1]+10),(a[0],a[1]+9)],'08455c',INK,3.4)
        cel(poly([a,b,e,d]),GOWN,None,GOWN3,(-7,-5)); stroke([a,b,e],'8ff0dc',2.4)
        X,Y=95+swing*13,-30-abs(swing)*8
        stroke([(0,-110),(50,-114,86,-104),(92,-80,X,Y-14)],INK,7.5); stroke([(0,-110),(50,-114,86,-104),(92,-80,X,Y-14)],GOLD,4)
        oval(0,-111,9,5,GOLD,INK,2.6)
        with at(X,Y-14,1,-swing*24):
            cel(poly([(-6,0),(6,0),(11,38),(4,34),(0,39),(-5,34),(-11,38)]),GOLD,GOLD2,None,(-4,0),3); rect(-7,-4,14,10,'ff7a59',3,INK,2.4)

def girl_head(m=0.,look=(0,0),lid=1.,brows=(0,0),smile=.7,turn=0.,pup=1.,cap=(0,0,0),swing=0.,shine=None,
              blush=.5,teen=False,wob=0.,wink=0,low=0.,sweat=0.,t=0.,mw=25,big=1.):
    fx=turn*13; j=m*17
    for s in (-1,1):
        x=s*70-turn*7; cel(curve([(x-s*8,-10),(x+s*10,-13),(x+s*13,8),(x+s*2,24),(x-s*9,16)]),SKIN,SKIN2,None,(-3,-3),3)
        dot(x+s*7,36,10,None,INK,6.5); dot(x+s*7,36,10,None,GOLD,3.2)
    face=curve([(-71,-28),(-70,14),(-52,56+j*.35),(-20,80+j),(20,80+j),(52,56+j*.35),(70,14),(71,-28),(46,-78),(-46,-78)])
    cel(face,SKIN,SKIN2,SKIN3,(-9,-7))
    with inside(face):
        if not teen: path([(-80,-80),(80,-80),(80,-46),(0,-54,-80,-42)],alpha(SKIN2,.85))
        for s in (-1,1): oval(s*48+fx,36,18,11,alpha('ff5d5a',.42*blush))
    for s in (-1,1):
        for q,h in ((0,0),(9,4),(4,9)): dot(s*(40+q)+fx*1.1,29+h,1.7,'8b4232')
    for s in (-1,1):
        l=0 if wink==s else lid
        eye(s*30+fx,2,(20 if s*turn<=0 else 18)*big,25*big,look,l,'7a4322',pup,shine=shine,lash=s,low=low)
        brow(s*31+fx*1.1,-37-brows[0]*13,17,s*brows[1]*8,HAIR,7.5)
    stroke([(fx*1.7-5,24),(fx*1.7+2,33,fx*1.7+8,26)],'7c3530',3.6)
    lips(fx*1.25,48,mw,m,smile,braces=teen,wob=wob)
    if teen:
        for x,y in ((-12,-32),(20,-40),(44,48)): dot(x+fx,y,3,'e4605a')
        for s in (-1,1):
            rect(s*31+fx-27,-26,54,55,'dff6ff22',19,INK,8); rect(s*31+fx-27,-26,54,55,None,19,'ff6f91',4)
        line(fx-5,-4,fx+5,-4,INK,8); line(fx-5,-4,fx+5,-4,'ff6f91',4)
        curls([(-52,-66,17),(-28,-76,19),(0,-80,20),(28,-76,19),(52,-66,17)],HAIR,HAIR2)
    else:
        curls([(-64,-42,14),(-48,-55,16),(-24,-60,14),(26,-60,14),(48,-55,16),(64,-42,14)],HAIR,HAIR2)
        mortar(*cap,swing,turn)
    for i in range(int(sweat*4+.9) if sweat else 0):
        k=(t*1.3+i*.37)%1; x=(-74,76,-60,64)[i]; y=-26+k*70
        cel(curve([(x,y-11),(x+6,y+2),(x,y+8),(x-6,y+2)]),'9be8ff','4cb4e8','ffffff',(-2,-2),2.2)

def girl_hair(t,teen=False,puff=0.):
    if teen:
        b=3*sin(t*5)
        for s in (-1,1): curls([(s*98,-62+b,34),(s*118,-34+b,26),(s*88,-26+b,26),(s*76,-78,18)],HAIR,HAIR2); rect(s*76-9,-68,18,16,GOLD,5,INK,3)
        return
    L=[]
    for s in (-1,1):
        for i,(x,y,r) in enumerate(((68,-46,28),(92,-18,31),(103,18,33),(105,56,33),(94,94,33),(70,122,29))):
            k=2.5*sin(t*3+i*.9+s)+puff*(8+i*3); L.append((s*(x+k),y-puff*12,r))
    curls(L,HAIR,HAIR2)

def girl(x,y,s=1.,r=0,t=0.,arms=(),head=(0,0,0),lean=0,teen=False,puff=0.,front=None,**f):
    """Contestant with head centre at x,y. arms: (side,hx,hy,pose,angle or None,bend,prop or None)."""
    with at(x,y,s,r):
        hx,hy,hr=head
        with at(hx,hy,1,hr): girl_hair(t,teen,puff)
        cel(curve([(-21+hx*.7,56),(-23,118),(23,118),(21+hx*.7,56)]),SKIN2,'7c3a34',None,(-7,-3))
        q=2*sin(t*2.6)
        if teen:
            for k in (-1,1): cel(curve([(k*60,120),(k*98,150),(k*104,330),(k*60,340)]),'ffb23e',GOLD2,None,(-5,-3))
            body=curve([(-24,102),(-72,122+q),(-92,170),(-88,330),(-94,640),(94,640),(88,330),(92,170),(72,122+q),(24,102)])
            cel(body,'8f62d8','5c3aa6','c79bff',(-12,-6))
            cel(curve([(-40,98),(-34,128),(0,146),(34,128),(40,98),(0,118)]),'a87bea','6c48b8',None,(-3,-4))
            for k in (-1,1): line(k*17,136,k*20+q,196,INK,7); line(k*17,136,k*20+q,196,CREAM,4); rect(k*52-8,122,16,150,'ffb23e',5,INK,3)
            star(0,232,30,GOLD,10,.72,t*.6,INK,3); dot(0,232,10,'8f62d8',INK,3)
        else:
            body=curve([(-24,104),(-66,120+q),(-88,160),(-100,320),(-134,640),(134,640),(100,320),(88,160),(66,120+q),(24,104)])
            cel(body,GOWN,GOWN2,GOWN3,(-14,-6))
            with inside(body):
                for k in (-1,1):
                    stroke([(k*52,250),(k*58,400,k*82,640)],GOWN2,6); stroke([(k*22,330),(k*24,480,k*38,640)],GOWN2,5)
            path([(-26,100),(0,168),(26,100),(0,116)],CREAM,INK,3.4); path([(-9,116),(9,116),(5,132),(9,160),(0,170),(-9,160),(-5,132)],'ff7a59',INK,2.6)
            for k in (-1,1):
                a=poly([(k*22,101),(k*44,110),(k*46,180),(k*52,372),(k*32,388),(k*13,374),(k*5,176)])
                cel(a,GOLD,GOLD2,'fff0a0',(-5,-3)); stroke([(k*13,350),(k*32,364),(k*51,348)],'ff7a59',5); star(k*30,318,11,'ff7a59',5,.45)
        for side,X,Y,pose,ang,bend,prop in arms:
            c=('8f62d8','5c3aa6','c79bff') if teen else (GOWN,GOWN2,GOWN3)
            g=limb(side*70,144+q,X,Y,bend,27,25 if teen else 43,*c); g=g if ang is None else ang
            dx,dy=X-side*70,Y-144; l=sqrt(dx*dx+dy*dy) or 1
            if teen: dot(X,Y,20,c[1],INK,3)
            else:
                with at(X,Y,1,limb_angle(side*70,144,X,Y,bend)): oval(0,0,13,42,'073f55',INK,3.2)
            if prop:
                with at(X,Y,1,g): prop()
            hand(X,Y,g,pose,-side)
        if front: front()
        with at(hx,hy-f.get('m',0)*4,1,hr): girl_head(teen=teen,t=t,**f)
        for side,X,Y,pose,ang,bend,prop in arms:
            if Y<95:
                g=limb_angle(side*70,144,X,Y,bend) if ang is None else ang
                if prop:
                    with at(X,Y,1,g): prop()
                hand(X,Y,g,pose,-side)

def limb_angle(sx,sy,hx,hy,bend):
    dx,dy=hx-sx,hy-sy; l=sqrt(dx*dx+dy*dy) or 1
    return atan(hy-(sy+hy)/2-dx/l*bend*2,hx-(sx+hx)/2+dy/l*bend*2)

def host_head(m=0.,look=(0,0),lid=.72,brows=(0,0),smile=.8,turn=0.,grin=True,flop=0.,t=0.,specs=False,low=0.,gleam=0.,wob=0.,uneven=0.,mw=39):
    fx=turn*15; j=m*24
    for s in (-1,1):
        x=s*64-turn*8; cel(curve([(x-s*6,-16),(x+s*13,-20),(x+s*17,6),(x+s*4,28),(x-s*8,18)]),TAN,TAN2,None,(-3,-3)); stroke([(x+s*8,-8),(x+s*2,2,x+s*6,14)],TAN2,3)
    face=curve([(-62,-52),(-64,8),(-66,58+j*.4),(-48,104+j),(-20,122+j),(20,122+j),(48,104+j),(66,58+j*.4),(64,8),(62,-52),(38,-88),(-38,-88)])
    cel(face,TAN,TAN2,TAN3,(-10,-8))
    with inside(face):
        for s in (-1,1): oval(s*48+fx,40,17,12,'ff625766'); path([(s*66,-60),(s*48,-60),(s*52,24),(s*66,30)],'e9e4f4',INK,2.6)
        path([(-70,-92),(70,-92),(70,-56),(10,-44,-70,-60)],alpha(TAN2,.7))
    stroke([(fx-1,108+j),(fx+2,114+j,fx,119+j)],TAN2,4)
    for s in (-1,1):
        eye(s*26+fx,-8,18,21,look,lid,'2f8fae',.85,TAN,TAN2,low)
        up=brows[0]+(uneven if s>0 else -uneven*.4)
        brow(s*28+fx*1.1,-42-up*13,20,s*brows[1]*8,INK,13,9); brow(s*28+fx*1.1,-42-up*13,20,s*brows[1]*8,'6b3b63',7.5,9)
    lips(fx*1.1,58,mw,m,smile,grin,wob=wob)
    cel(curve([(fx-3,-12),(fx*2+12,14),(fx*2+16,30),(fx*1.7,38),(fx*1.4-15,31),(fx-8,14)]),TAN,TAN2,TAN3,(-5,-4),3)
    for s in (-1,1): ink.C.drawPath(curve([(fx*1.4+s*3,45),(fx*1.4+s*22,40),(fx*1.4+s*44,47-smile*6),(fx*1.4+s*22,49)]),style('5a3550'))
    if specs:
        for s in (-1,1): oval(s*25+fx*1.3,16,23,15,'e6fbff66',INK,6); oval(s*25+fx*1.3,16,23,15,None,GOLD,2.6)
        line(fx*1.3-3,14,fx*1.3+3,14,INK,5)
    f=flop*8+2.5*sin(t*4)
    hair=curve([(-67,-26),(-75,-72),(-66,-108),(-32,-133),(22,-143),(74,-158+f*.5),(112,-172+f),(128,-150+f),(106,-120+f*.6),(78,-90),(67,-28),(55,-66),(30,-74),(-2,-64),(-32,-76),(-55,-58)])
    cel(hair,'e6def6','a795cc','ffffff',(-9,-9))
    with inside(hair):
        for a in ([(-58,-62),(-46,-104,18,-112),(82,-116,126,-158+f)],[(-34,-74),(-6,-98,34,-96),(76,-98,104,-124+f)],[(-70,-74),(-54,-122,14,-129),(70,-132,114,-170+f)],[(0,-66),(26,-84,72,-84)]): stroke(a,'a795cc',4.2)
        stroke([(-48,-106),(-22,-126,18,-125),(48,-126,66,-134+f*.5)],'ffffff',7)
    if gleam>0: star(fx+24,62,34*gleam,'ffffff',4,.12,t*1.5); star(fx+24,62,15*gleam,'fff7c0',4,.3,t*1.5+.7)

def host(x,y,s=1.,r=0,t=0.,arms=(),head=(0,0,0),front=None,**f):
    with at(x,y,s,r):
        hx,hy,hr=head; q=2*sin(t*2.4)
        cel(curve([(-26+hx*.6,80),(-28,144),(28,144),(26+hx*.6,80)]),TAN2,'a34f3c',None,(-7,-3))
        body=curve([(-30,130),(-90,146+q),(-122,190),(-112,330),(-104,640),(104,640),(112,330),(122,190),(90,146+q),(30,130)])
        cel(body,SUIT,SUIT2,SUIT3,(-14,-6))
        with inside(body):
            for k in range(-6,7):
                line(k*24,130,k*24-6,640,'ffb06a40',4)
            for k in range(10): line(-130,170+k*34,130,176+k*34,'8b1c4833',4)
        path([(-32,132),(0,360),(32,132),(0,146)],CREAM,INK,3.4)
        for k in (170,200,230,260): stroke([(-14,k),(0,k+8,14,k)],CREAM2,4)
        for k in (0,1): dot(0,206+k*46,4.4,GOLD,INK,2.2)
        for k in (-1,1):
            cel(poly([(k*30,128),(k*62,142),(k*76,212),(k*54,220),(k*62,240),(k*2,392),(k*4,350)]),'6a1f63','471247','b8509a',(-5,-3))
        cel(poly([(66,250),(98,246),(96,272),(68,274)]),SUIT,SUIT2,None,(-3,-3),2.6); path([(70,250),(76,228),(84,240),(92,226),(96,247)],GOLD,INK,2.8)
        for k in (-1,1): cel(curve([(0,152),(k*22,134),(k*48,130),(k*50,154),(k*48,178),(k*22,170)]),GOLD,GOLD2,'fff3a8',(-5,-5))
        cel(curve([(-10,142),(10,142),(12,154),(10,166),(-10,166),(-12,154)]),GOLD,GOLD2,None,(-3,-3),3)
        def hands(high):
            for side,X,Y,pose,ang,bend,prop in arms:
                if (Y<160)!=high: continue
                a=limb_angle(side*96,176,X,Y,bend); g=a if ang is None else ang
                with at(X,Y,1,a): rect(-14,-23,20,46,CREAM,5,INK,3.2); dot(-4,15,4,GOLD,INK,2)
                if prop:
                    with at(X,Y,1,g): prop()
                hand(X,Y,g,pose,-side,1.35,TAN,TAN2)
        for side,X,Y,pose,ang,bend,prop in arms: limb(side*96,176+q,X,Y,bend,33,24,SUIT,SUIT2,SUIT3)
        hands(False)
        if front: front()
        with at(hx,hy-f.get('m',0)*5,1,hr): host_head(t=t,**f)
        hands(True)

# ---------------------------------------------------------------- props

def mic():
    with at(20,0,1,90):
        rect(-8,-4,16,72,grad(-8,0,8,0,'6b5a88','2d2146'),6,INK,3); rect(-11,-14,22,14,GOLD,4,INK,3)
        dot(0,-32,23,radial(-8,-40,34,'ffffff','b7c3dc','6d7ba6'),INK,3.4)
        for k in (-10,0,10): stroke([(k-9,-48),(k+4,-32,k-3,-14)],'5d6a9466',2); line(-20,-32+k,20,-32+k,'5d6a9466',2)
        rect(-23,-35,46,6,GOLD,3,INK,2)

def badge(x,y,k,s=1,r=0,cord=0,t=0.):
    c=('ff7a59','36c2b4','8f7bff')[k]
    with at(x,y,s,r):
        if cord: line(-9,-cord,0,-62,INK,9); line(9,-cord,0,-62,INK,9); line(-9,-cord,0,-62,c,5); line(9,-cord,0,-62,c,5)
        rect(-9,-72,18,16,'c9d2e6',4,INK,2.8)
        p=sk.Path(); p.addRoundRect(sk.Rect.MakeXYWH(-42,-58,84,116),9,9); cel(p,'fffdf2',CREAM2,None,(-5,-5),3.2)
        with inside(p): rect(-44,-60,88,32,c); line(-44,-28,44,-28,INK,2.6)
        text('INTERN',0,-35,25,'ffffff','tall')
        rect(-26,-20,52,48,('ffe2a0','c9f3e2','ded2ff')[k],5,INK,2.4)
        curls([(-11,-4,8),(11,-4,8),(0,-9,9),(-13,7,7),(13,7,7)],HAIR,HAIR2); oval(0,4,10,12,SKIN,INK,2.2)
        dot(-4,2,1.6,INK); dot(4,2,1.6,INK); stroke([(-4,8),(0,12,4,8)],INK,1.8)
        text(f'SUMMER {k+1}',0,48,18,INK,'tall')
        path([(-40,-20),(-28,-56),(-14,-56),(-40,10)],'ffffff44')

def scroll_diploma():
    with at(17,0,1,90):
        rect(-62,-13,124,26,grad(0,-13,0,13,'fffbea',CREAM,CREAM2),10,INK,3.2)
        for k in (-1,1): oval(k*60,0,6,13,CREAM2,INK,2.8); oval(k*60,0,2.6,6,None,INK,1.6)
        rect(-24,-14,12,28,'ff5b6b',3,INK,2.6)

def panel(x,y,w,h,letter,num,c,c2,lit=1.,t=0.,s=1.,r=0,sub=None,flip=1.,dots=True):
    """Bulb-framed answer card."""
    if abs(flip)<.06: return
    with at(x,y,s,r,s*abs(flip)):
        if lit>.5: glow(0,0,max(w,h)*.95,c,.65*(lit-.3))
        rect(-w/2-4,-h/2+6,w+22,h+12,alpha(INK,.6),24); rect(-w/2-12,-h/2-12,w+24,h+24,grad(0,-h/2,0,h/2,'ffe07a',GOLD2),24,INK,4)
        rect(-w/2,-h/2,w,h,grad(0,-h/2,0,h/2,c,c2) if lit>.3 else grad(0,-h/2,0,h/2,'55507c','2f2a58'),16,INK,3.5)
        if flip>0:
            path([(-w/2+10,-h/2+8),(w/2-10,-h/2+8),(w/2-24,-h*.16),(-w/2+10,-h*.05)],'ffffff24')
            q=min(w,h,160); dot(-w/2+q*.24,-h/2+q*.24,q*.18,CREAM,INK,3); text(letter,-w/2+q*.24,-h/2+q*.33,q*.26,INK,'tall')
            text(num,3,h*.33+4,h*.86,INK,'tall'); text(num,0,h*.33,h*.86,'fffbe6' if lit>.3 else '8f88b8','tall',edge=INK,lw=9)
            if sub: text(sub,w/2-14,h*.36,h*.2,'fffbe6','tall','right',INK,6)
        if dots: bulbs(frame_pts(-w/2-6,-h/2-6,w+12,h+12,34),t if lit>.3 else 0,4.6)

def lectern(y,t,label=None,c='c22b52'):
    p=poly([(70,y),(470,y),(444,1000),(96,1000)]); cel(p,grad(0,y,0,960,c,'5c1440'),None,None)
    for k in range(7): line(110+k*53,y+20,122+k*49,1000,'ffb45a44',5)
    rect(48,y-22,444,34,grad(0,y-22,0,y+12,'ffe588',GOLD2),12,INK,4)
    bulbs([(78+k*48,y+30) for k in range(9)],t,6)
    if label is not None:
        rect(196,y+58,148,130,'1f1038',16,INK,4); text(label,270,y+168,130,'ffd54a','tall')

def burst(x,y,r,c,n=14,rot=0): star(x,y,r,c,n,.62,rot,INK,4)

def speed(cx,cy,c,t,n=26,inner=230):
    r=Random(int(t*12))
    for i in range(n):
        a=2*pi*(i+r.random()*.8)/n; q=inner+r.random()*80; b=.018+.02*r.random()
        path([(cx+q*cos(a),cy+q*1.25*sin(a)),(cx+900*cos(a-b),cy+900*sin(a-b)),(cx+900*cos(a+b),cy+900*sin(a+b))],c)

def qmark(x,y,s,r,c=GOLD): 
    with at(x,y,s,r): text('?',3,34,96,INK,'bold',edge=INK,lw=12); text('?',0,30,96,c,'bold')

def phone(call=False,t=0.):
    with at(58,-4,1,90):
        rect(-33,-62,66,124,'2a2146',12,INK,3.6); rect(-27,-54,54,108,grad(0,-54,0,54,'7ff0c8','28a8a0'),7)
        dot(0,-16,17,CREAM,INK,2.6); text('?',0,-6,28,INK); dot(0,30,11,'3fd46b','ffffff',2.4)

# ---------------------------------------------------------------- shots

def s0(u,t,m):
    b=back(clip(u*3.2+.55)); z=1+.07*u
    with cam(270,400-10*u,z):
        scene('wide',1.5)
        glow(270,330,430,'ffd45a',.75); rays(270,330,820,14,'ffe58a2c',t*.35)
        cash(t,9,11,150,.45,.75); cash(t+3,7,21,300,.8,1.25)
        with at(270,322-30*(1-b),mix(.9,1,b),1.2*sin(t*3)):
            for x in (-150,150): line(x,-400,x,-110,INK,9); line(x,-400,x,-110,GOLD,4)
            cel(curve([(-250,-70),(-200,-128),(-80,-136),(0,-168),(80,-136),(200,-128),(250,-70),(242,0),(250,70),(200,122),(0,136),(-200,122),(-250,70),(-242,0)]),'a01f4c','5c1440','ff7a59',(-9,-10),5)
            rect(-216,-84,432,168,grad(0,-84,0,84,'fff9dc','ffe28a'),22,INK,5)
            pop=1+.035*sin(t*12)
            with at(0,0,pop): text('$182,000',5,57,152,'8b1c48','tall'); text('$182,000',0,52,152,'ee3f45','tall',edge=INK,lw=9)
            star(0,-126,30,GOLD,5,.45,0,INK,3.5)
            bulbs([(x*1.,y) for x,y in frame_pts(-229,-98,458,196,38)],t,7.5)
        for i in range(5):
            a=t*2+i*1.3; star(70+i*100,205+((i*83)%240),16*max(0,sin(a*2)),'ffffff',4,.14)
    for i,(x,y,s,r) in enumerate(((60,735,1.25,-6),(190,752,1.2,4),(330,742,1.25,-3),(470,752,1.25,6),(10,800,1.4,3),(130,812,1.4,-4),(265,806,1.45,2),(400,814,1.4,-3),(530,806,1.4,5),(60,880,1.6,2),(220,886,1.6,-3),(380,884,1.6,3),(530,890,1.6,-2),(140,955,1.7,0),(320,958,1.7,2),(480,958,1.7,0))):
        bundle(x,y+4*sin(t*4+i),s,r)
    girl(408,590+8*sin(t*6)+60*(1-ease(u*4+.35)),.64,3*sin(t*5),t,((-1,-46,214,'grip',-10,-34,None),(1,46,214,'grip',190,34,None)),(0,0,-7),front=lambda: bundle(0,206,1.35,-4+3*sin(t*9)),
         m=.6+.1*sin(t*9),smile=.8,lid=1,brows=(1.4,.4),look=(-.35,-.8),pup=.9,cap=(0,-5-5*abs(sin(t*6)),3*sin(t*6)),swing=sin(t*6),big=1.12,blush=1)
    host(118,590+90*(1-ease(u*4+.35)),.62,-5+2*sin(t*5),t,((1,205,20,'open',-48,-24,None),(-1,-150,215,'open',150,-24,None)),m=m,look=(.8,-.7),turn=.5,brows=(1,0),lid=.95)
    lights(t); vignette()

def s1(u,t,m):
    k=ease(u*3); z=1+.13*smooth(u); hop=-26*exp(-5*u)*abs(cos(u*16))
    with cam(270,390,z,-2+4*u):
        scene('red',5); speed(270,340,'ffe58a66',t)
        cash(t,9,3,230,.6,1)
        girl(270,335,1.42,1.2*sin(t*22)*(1-u*.7),t,((-1,-96,94,'flat',-68,-30,None),(1,96,94,'flat',-112,30,None)),puff=.5*k,
             m=.62+.3*m,smile=.15,lid=1,brows=(1.5+.3*sin(t*9),.5),pup=.98+.08*sin(t*10),shine='$',cap=(0,hop-14-6*sin(t*7),5*sin(t*6)),swing=sin(t*7),mw=22,big=1.14,blush=1)
        glow(270,640,420,'ffd24a',.32+.1*sin(t*9))
    cash(t+2,6,8,330,1.5,2.2,True); vignette()

def s2(u,t,m):
    k=ease(u*2.4); z=mix(1,1.17,smooth(u))
    with cam(270,370,z,3-5*u):
        scene('teal',4); lights(t,k=.22); motes(t)
        bulbs([(270+238*cos(a*pi/15),330+262*sin(a*pi/15)) for a in range(30)],t,8)
        host(262,330+4*sin(t*4),1.4,mix(-7,3,k),t,((-1,-62,146,'grip',-66,46,mic),(1,mix(120,96,k),mix(290,206,k)-m*10,'point',mix(-30,-58,k)+8*sin(t*6),-42,None)),
             (8*sin(t*2.4),0,5*sin(t*2.2)),m=m,look=(.1+.3*sin(t*1.8),.1),lid=.66,brows=(.7+.6*sin(t*8),-.2),turn=.35*sin(t*1.8),uneven=.7,gleam=pulse(u,.68,.8)*(1-pulse(u,.9,1)))
    vignette()

def friend(x,y,s,t,skin,skin2,hair,c,c2,sign=None,seed=0):
    j=-14*abs(sin(t*6+seed))
    with at(x,y+j,s,3*sin(t*6+seed)):
        for k in (-1,1): limb(k*46,96,k*72,-66,k*22,17,14,c,c2,None); hand(k*72,-66,-90+k*(-14+14*sin(t*9+seed)),'open',-k,1,skin,skin2)
        cel(curve([(-20,72),(-58,92),(-70,300),(70,300),(58,92),(20,72)]),c,c2,None)
        if seed: curls([(-48,-22,22),(48,-22,22),(-54,14,20),(54,14,20),(0,-46,34)],hair,'9c5a3a')
        cel(curve([(-48,-22),(-44,28),(0,58),(44,28),(48,-22),(0,-54)]),skin,skin2,None)
        if not seed: cel(curve([(-52,-14),(-50,-56),(0,-76),(50,-56),(52,-14),(26,-34),(-18,-30)]),hair,None,None)
        for k in (-1,1): stroke([(k*18-9,2),(k*18,-10,k*18+9,2)],INK,4)
        lips(0,20,18,.62,.9)

def s3(u,t,m):
    z=mix(1.1,1,ease(u*1.6))
    with cam(270,400,z,1.5*sin(t*1.5)):
        scene('red',3); lights(t,k=.36); rays(270,330,800,12,'fff0a81c',t*.3)
        y=318-20*abs(sin(t*5))+120*(1-back(u*3.5+.35))
        girl(270,y,1.24,3*sin(t*5),t,((-1,-146,48,'open',-105+24*sin(t*13),-26,None),(1,138,26,'grip',-62+8*sin(t*6),26,scroll_diploma)),(0,0,-3*sin(t*5)),
             m=.34,smile=1,lid=blink(t,.8),brows=(.9,.2),look=(0,0),cap=(0,-3-4*abs(sin(t*5)),2*sin(t*5)),swing=sin(t*5),blush=1,low=.12)
        friend(66,566,1.02,t,'f2b98c','cf7f5e','c95b35','8f7bff','5b46b8',seed=1.4)
        friend(476,572,1.02,t+.3,'8c5236','65342e','2b1830','ffb23e',GOLD2)
    crowd(t,900); confetti(t,60); vignette(k=.45)

def gear(x,y,r,c,rot,edge=INK):
    p=[]; n=10
    for i in range(n):
        for d,q in ((-.2,r*.78),(-.13,r),(.13,r),(.2,r*.78)):
            a=2*pi*(i+d)/n+rot; p.append((x+q*cos(a),y+q*sin(a)))
    cel(poly(p),c,GOLD2,'fff0a0',(-r*.07,-r*.07),4); dot(x,y,r*.34,'127798',edge,4)

def s4(u,t,m):
    k=ease(u*3)
    with cam(270+8*sin(t),390,1.02+.07*u,-3+3*u):
        scene('teal',4); gear(120,260,104,GOLD,t*.9); gear(446,190,66,'ff9b6a',-t*1.4+.3); gear(462,452,84,'ffe27a',t*1.1); lights(t,k=.2)
        def card():
            with at(24,-46,1,90-0):
                rect(-74,-54,148,108,alpha(INK,.35),8)
                rect(-78,-60,148,108,'fffdf2',8,INK,3.6); rect(-78,-60,148,22,'ee4a45',6,INK,3)
                for q in range(3):
                    rect(-64,-26+q*23,14,14,None,3,INK,2.6); rect(-42,-23+q*23,(96,76,88)[q],7,'c8b6a0',3)
                stroke([(-62,-20),(-57,-14),(-48,-30)],'2ba66a',4.5)
        host(262,316+3*sin(t*5),1.32,2,t,((1,mix(150,112,k),mix(330,216,k),'grip',-90+5*sin(t*4),-44,card),(-1,-112,200-m*16,'open',-112,-34,None)),
             (-4,0,-5+3*sin(t*2)),m=m,look=(.55,.62) if u<.5 else (.1,0),lid=.75,brows=(.5+.4*u,0),uneven=1.1*smooth(u*2),turn=.4*(1-u))
    vignette()

def s5(u,t,m):
    k=back(u*3.6+.15); snap=pulse(u,.12,.3)
    with cam(270,395,1+.09*u,4*(1-k)-3*u):
        scene('red',4); rays(270,330,820,16,'fff0a830',t*.4)
        girl(270,268-10*k,1.22,-2+2*sin(t*3),t,((-1,-112,230,'flat',-100,-30,None),(1,112,230,'flat',-80,30,None)),(0,0,4*sin(t*3)),
             m=m,smile=1,lid=blink(t,1.6)*.82,brows=(.8,-.35),look=(0,.1),swing=sin(t*4)*.7,blush=.9,low=.2)
        with at(270,508+80*(1-k),mix(.7,1,k),-3+1.5*sin(t*3)):
            rect(-198,-104,404,214,alpha(INK,.4),10)
            p=poly([(-204,-112),(204,-112),(204,104),(-204,104)]); cel(p,'fffbe8','f0d8a8',None,(-10,-10),4.5)
            rect(-190,-98,380,188,None,5,GOLD2,5); rect(-181,-89,362,170,None,3,'13909a',2)
            text('BACHELOR OF SCIENCE',0,-46,36,INK,'tall'); line(-120,-32,120,-32,GOLD2,3)
            text('MECHANICAL',0,8,49,'13808c','tall'); text('ENGINEERING',0,54,49,'13808c','tall')
            star(148,54,37,GOLD,14,.78,t*.4,INK,3); dot(148,54,20,GOLD2,INK,2.5); star(148,54,13,'fff7c0',5,.45)
            path([(134,82),(128,126),(144,114),(154,128),(160,84)],'ee4a45',INK,3)
            q=(t*.8)%1.6; x=-260+q*400
            with inside(p): path([(x,-112),(x+46,-112),(x-14,104),(x-60,104)],'ffffff77')
            for h in (-1,1): hand(h*206,30,90+h*90,'grip',h,1.45)
    for i in range(6): star(60+i*86,180+(i*137)%420,24*max(0,sin(t*5+i*1.7)),'ffffff',4,.13)
    vignette(k=.45)

def sun(x,y,r,t,on):
    if on: glow(x,y,r*2.4,'ffd24a',.7)
    star(x,y,r*1.42,GOLD if on else '1d6388',12,.68,t*.8,INK,3.6); dot(x,y,r*.86,'ffe98a' if on else '2a7a9c',INK,3.4)
    if on:
        for k in (-1,1): rect(x+k*r*.32-r*.27,y-r*.26,r*.54,r*.36,INK,5)
        line(x-r*.5,y-r*.18,x+r*.5,y-r*.18,INK,3); stroke([(x-r*.34,y+r*.3),(x,y+r*.62,x+r*.34,y+r*.3)],INK,3.4)

def s6(u,t,m):
    with cam(270,400,1.03+.06*u,4-5*u):
        scene('teal',4); lights(t,k=.22)
        for i in range(3):
            on=u>.08+i*.2; p=1+.35*exp(-9*max(0,u-.08-i*.2))*on
            sun(94+i*176,(212,172,212)[i],40*p,t,on)
        k=back(u*3+.2)
        host(250,452+3*sin(t*4),1.2,-3,t,((1,150,mix(260,58,k)-m*6,'three',-84+7*sin(t*6),30,None),(-1,-104,262,'fist',30,40,None)),
             (0,0,6*sin(t*2.2)),m=m,look=(.45,-.25),lid=.8,brows=(.9,0),uneven=.5,turn=.3)
    vignette()

def s7(u,t,m):
    k=[back(u*3.4+.25-i*.2) for i in range(3)]
    with cam(270,400,1.0+.07*u,-7+4*u):
        scene('red',4); rays(270,300,820,14,'fff0a82c',-t*.4)
        girl(270,270+3*sin(t*5),1.2,3*sin(t*2.5),t,((-1,-150,120,'fist',-100,-20,None),(1,150,120,'fist',-80,20,None)),(0,0,-6+3*sin(t*3)),
             m=m,smile=1,wink=1 if .5<u<.86 else 0,lid=.86,brows=(.8,-.3),look=(0,.1),swing=sin(t*3),low=.18,blush=.9)
        for i in range(3):
            x=(104,270,436)[i]; y=mix(720,(500,524,500)[i],k[i])
            badge(x,y,i,1.52,(9,0,-9)[i]+6*sin(t*4+i),(80,104,80)[i])
        for i in range(3): star((150,322,480)[i],(428,450,428)[i],26*max(0,sin(t*6-i*1.2)),'ffffff',4,.13)
    vignette(k=.45)

def s8(u,t,m):
    with cam(mix(300,262,ease(u*1.5)),400,1.05,1-2*u):
        scene('wide',2.5); lights(t,k=.32)
        with at(332,336,1,1.3*sin(t*2)):
            glow(0,0,330,'ffb43c',.5)
            for x in (-120,120): line(x,160,x*1.15,480,INK,17); line(x,160,x*1.15,480,GOLD2,10)
            rect(-168,-196,336,390,grad(0,-196,0,194,'ffe588',GOLD2),28,INK,5); rect(-142,-170,284,338,radial(0,20,240,'7a4ad8','3a1f8a','21104f'),16,INK,4)
            with inside(poly([(-142,-170),(142,-170),(142,168),(-142,168)])): rays(0,40,320,12,'b490ff30',t*.7)
            text('YEARS OF',0,-116,48,CREAM,'tall',edge=INK,lw=6); text('EXPERIENCE',0,-70,48,CREAM,'tall',edge=INK,lw=6)
            q=1+.07*sin(t*7)
            with at(0,54,q,7*sin(t*4)): text('?',7,78,220,'1b0a3a'); text('?',0,72,220,GOLD,edge=INK,lw=12)
            bulbs(frame_pts(-155,-183,310,364,39),t,7)
        host(104,430+4*sin(t*4),.96,-4,t,((1,mix(120,196,ease(u*3)),186-m*14,'open',-28+6*sin(t*5),-22,None),(-1,-24,206,'grip',-64,40,mic)),
             (4,0,5+3*sin(t*2)),m=m,look=(-.3+.7*sin(t*1.5),0),lid=.7,brows=(.8+.5*sin(t*6),0),turn=-.2+.4*sin(t*1.5),uneven=.6)
    motes(t); vignette()

CHOICES=(('A','0','36d0b8','0b6b88'),('B','1','ffb23e','c95323'),('C','5','ff6077','92204f'))

def rear_girl(x,y,s,t,look=0):
    with at(x,y,s,look):
        curls([(k*q,h,34) for k in (-1,1) for q,h in ((62,-20),(88,18),(90,64),(66,100))]+[(0,30,72),(0,88,56)],HAIR,'4c274b')
        stroke([(-46,2),(0,-14,46,2)],HAIR2,6); stroke([(-84,6),(-96,22,-94,44)],HAIR2,5)
        cel(curve([(-40,128),(-104,150),(-140,330),(140,330),(104,150),(40,128)]),GOWN,GOWN2,GOWN3,(-12,-6)); mortar(0,6,0,sin(t*3)*.5)

def s9(u,t,m):
    with cam(270,400,1+.05*u):
        scene('dark',2); lights(t,'b89cff',.26); rays(270,350,800,18,'b490ff14',t*.3)
        active=min(2,int(max(0,u-.12)/.27)) if u<.93 else -1
        for i,(a,n,c,d) in enumerate(CHOICES):
            f=max(0,back((u-i*.16)*6+.55)) if (u-i*.16)*6>-.55 else 0; hot=active==i
            panel(270+(0 if not hot else 6*sin(t*20)),208+i*154,360,112,a,n,c,d,1 if hot else .75,t,1.06 if hot else .97,(-1.5,1.2,-1)[i]+.6*sin(t*2+i),('YEARS','YEAR','YEARS')[i],flip=f)
        rear_girl(270+70*sin(t*.9),786,1.05,t,5*sin(t*1.4))
    motes(t,'cdbaff'); vignette('080318',.6)

def s10(u,t,m):
    c=min(2,int(u*3)); p=u*3-c
    with cam(270,400,1.0+.09*u,1.6*sin(t*2)):
        scene('dark',3); glow(270,290,360,'ff5a5a',.25+.3*exp(-4*p)); rays(270,290,820,16,'ff8a8a16',t*.6)
        with at(270,292,1+.06*exp(-6*p)):
            dot(5,9,150,'08031899'); dot(0,0,148,grad(0,-148,0,148,'ffe588',GOLD2),INK,5); dot(0,0,124,radial(0,-20,140,'fffbe6','ffe0a0'),INK,4)
            ink.C.drawArc(sk.Rect.MakeLTRB(-122,-122,122,122),-90,-360*(1-p),True,style(('ffc93f99','ff9a4aaa','ff5a5abb')[c]))
            for i in range(12): a=i*pi/6; line(106*cos(a),106*sin(a),118*cos(a),118*sin(a),INK,4)
            with at(0,0,1.2-.2*ease(p*4)): text(str(3-c),6,76,214,'8b1c48'); text(str(3-c),0,70,214,'ee3f45',edge=INK,lw=12)
            bulbs([(136*cos(i*pi/12),136*sin(i*pi/12)) for i in range(24)],t*1.6,6)
        cel(poly([(28,508),(512,508),(620,1010),(-80,1010)]),grad(0,508,0,900,'7a4ad8','2a1665'),None,'c9a8ff',(-6,-8),4.5)
        hx=mix((105,435,270)[c],(435,270,105)[c],smooth(p*1.5))
        for i,(a,n,q,d) in enumerate(CHOICES):
            x=105+i*165; near=clip(1-abs(hx-x)/90)
            oval(x,574,70,34,'1b0a3a',INK,4); glow(x,552,120,q,.35+.4*near)
            b=sk.Path(); b.addOval(sk.Rect.MakeLTRB(x-60,522,x+60,582)); oval(x,564,60,30,d,INK,4); cel(b,q,None,'ffffff',(-5,-8),4); text(n,x,572,56,'fffbe6','tall',edge=INK,lw=6)
        y=640+8*sin(t*9)
        limb(hx*.5+150,1010,hx+4,y+78,8,46,54,GOWN,GOWN2,GOWN3); oval(hx+4,y+76,50,17,'073f55',INK,4); hand(hx+4,y+80,-90+5*sin(t*31),'point',1,2.1)
    motes(t,'cdbaff'); vignette('080318',.62)

def s11(u,t,m):
    hit=.68; k=clip((u-hit+.09)/.09)**2 if u<hit else 1; w=pulse(u,.42,.58); q=exp(-9*(u-hit)) if u>=hit else 0
    with cam(270+9*q*sin(t*80),400+10*q*cos(t*70),1.02+.06*u+.04*q,-2+2*u):
        scene('red',4); lights(t,k=.3)
        if u>hit: rays(388,560,900,18,alpha('fff3a8',.55*q+.12),t)
        Y=mix(mix(250,30,w),262,k)
        girl(250,300,1.24,mix(-3,4,k),t,((-1,-104,262,'fist',30,-38,None),),(0,mix(0,8,k),-4+3*sin(t*3)),
             m=m,smile=.9,lid=blink(t,.3)*.74,brows=(.5,-.7),look=(.1,0),swing=sin(t*4)*.6+q,cap=(0,-16*q,4*q),low=.15,turn=.15)
        lectern(622,t,'0' if u>hit else None); hand(128,604+4*sin(t*6),14,'flat',1,1.5)
        oval(388,602,78,24,'5c1440',INK,4); d=16*k
        rect(328,552+d,120,48-d,'0b6b88',18,INK,4); oval(388,552+d,60,21,'36d0b8',INK,4); text('0',388,566+d,40,'fffbe6','tall',edge=INK,lw=5)
        ax,ay=250+1.24*70,300+1.24*146; hx=mix(mix(420,474,w),392,k); hy=mix(mix(470,250,w),534+d,k)
        limb(ax,ay,hx,hy-14*k,mix(38,-30,k),33,48,GOWN,GOWN2,GOWN3); a=mix(-80,82,k) if k else -80
        hand(hx,hy-10*k,mix(-80,8,k),'flat',-1,1.7)
        if q>.02:
            for i in range(11):
                a=pi+i*pi/10; r=90+190*(1-q); line(388+r*cos(a),560+r*.8*sin(a),388+(r+50*q)*cos(a),560+(r+50*q)*.8*sin(a),INK,11); line(388+r*cos(a),560+r*.8*sin(a),388+(r+50*q)*cos(a),560+(r+50*q)*.8*sin(a),'fff3a8',6)
    vignette()

def s12(u,t,m):
    q=exp(-4*u); fl=.5+.5*sin(t*18)
    with cam(270+16*q*sin(t*70),400+12*q*cos(t*57),1.12-.1*ease(u*2),-3*q*sin(t*40)):
        scene('dark',3); rect(-60,-60,660,1100,alpha('d3123a',.45+.18*fl)); rays(210,290,900,16,'ff5a5a30',t*.5)
        k=back(u*5+.45)
        with at(250,262,mix(.6,1.12,k),6*q*sin(t*30)):
            glow(0,0,330,'ff3048',.6+.2*fl)
            for a in (45,-45):
                with at(0,0,1,a): rect(-206,-38,412,76,INK,20)
            for a in (45,-45):
                with at(0,0,1,a): rect(-198,-30,396,60,grad(0,-30,0,30,'ff7a6a','d3123a'),14); rect(-184,-23,368,11,'ffc6b0aa',6)
            for a in (45,-45):
                with at(0,0,1,a):
                    for i in range(-4,5): bulb(i*43,6,7,1 if (i+int(t*10))%2 else .3)
        cy=-14-46*4*u*(1-u)
        girl(178,486+6*sin(t*34)*(1-u*.6),1.1,-3,t,((-1,-120,96,'open',-112+5*sin(t*30),-22,None),(1,118,110,'open',-66+5*sin(t*31),22,None)),puff=1.1*(1-.3*u),
             m=.86,smile=-.5,lid=1,pup=.34,brows=(1.7,.8),mw=20,big=1.2,cap=(-8*u,cy,-13*u+5*sin(t*9)),swing=sin(t*15),sweat=.7,blush=.1)
        host(mix(650,440,ease(u*3)),500,.98,-9,t,((-1,-92,72+m*8,'flat',-74,-30,None),),(-6,0,-6+3*sin(t*4)),m=m*.8,look=(-.75,.05),lid=.8,brows=(.8,.9),smile=.25,turn=-.7,wob=0)
    vignette('2a0014',.6)

def s13(u,t,m):
    k=back(u*4+.3); q=clip((u-.62)/.09)
    with cam(270,400,1.0+.05*u+.03*exp(-14*abs(u-.71)),1.5*sin(t*1.7)):
        scene('dark',3); rays(270,330,900,18,'ff8a9a2e',t*.5); lights(t,'ffd7a0',.34)
        for i,x in ((0,92),(1,448)): panel(x,196,118,92,*CHOICES[i][:2],*CHOICES[i][2:],0,t,.86,(-6,6)[i],dots=False)
        panel(270,366,300,280,'C','5','ff6077','92204f',1.2,t*1.4,mix(.75,1,k)*(1+.015*sin(t*9)),2*sin(t*2))
        text('YEARS',270,496,42,'fffbe6','tall',edge=INK,lw=6)
        if q>0:
            with at(300,560,mix(2.6,1,q*q),-9): rect(-168,-40,336,80,'fff3d6',12,INK,5); rect(-158,-30,316,60,None,8,'d3123a',5); text('MINIMUM',0,24,64,'d3123a','tall')
        host(92,640+60*(1-ease(u*4+.4)),.86,-5,t,((1,132,24,'point',-52+4*sin(t*7),-24,None),),(0,0,4*sin(t*3)),m=m,look=(.5,-.5),lid=.7,brows=(.7,0),turn=.5,uneven=.7,gleam=.8*max(0,sin(t*3)))
    confetti(t,24,9); vignette('12041f',.55)

def s14(u,t,m):
    with cam(270,390,1+.13*smooth(u),-2):
        scene('red',6); rect(-60,-60,660,1100,'2a1a6899'); beam(270,-60,0,1000,260,'fff0c0',.55)
        r=mix(0,1,ease(u*3))
        girl(270,322+5*sin(t*2.4),1.42,0,t,((-1,-104,mix(300,222,r),'grip',-92,-34,None),(1,104,mix(300,222,r),'grip',-88,34,None)),(0,0,8+2*sin(t*2)),
             m=m*.8,smile=.25 if m>.1 else -.15,lid=blink(t,1.2),brows=(1.1,1.5),look=(.05,-.25),pup=1.3,big=1.12,swing=.4*sin(t*2),blush=1,mw=17,wob=1 if m<.05 else 0)
        for i in range(3): badge((112,270,428)[i],mix(700,(560,580,560)[i],r)+4*sin(t*5+i),i,1.34,(-13,0,13)[i]+3*sin(t*4+i))
        for h in (-1,1): hand(270+h*72,678-30*r+4*sin(t*5),-90+h*10,'grip',h,1.5)
    motes(t); vignette('12041f',.6)

def s15(u,t,m):
    k=ease(u*1.5); L=mix(120,900,k)
    with cam(270,mix(370,420,k),1.06-.05*u,1.5*sin(t*1.6)):
        scene('teal',3.5); lights(t,k=.22)
        host(168,316+3*sin(t*5),1.12,-4,t,((1,164,-4,'grip',-70,34,None),(-1,-78,270,'fist',20,-44,None)),
             (6,0,6),m=m,look=(.8,.35),lid=.8,brows=(.9,.1),turn=.6,specs=True,uneven=.4)
        # ribbon: down past the hand, then swooping toward camera
        def P(d):
            if d<430: return (392+14*sin(d*.012+t*3),232+d,mix(74,92,d/430))
            a=(d-430)/470; return (392-250*sin(a*1.9)+10*sin(t*3+a*5),662+230*a+34*sin(a*7+t*2),mix(92,150,a))
        n=max(3,int(L/22)); pts=[P(L*i/n) for i in range(n+1)]
        left=[(x-w,y) for x,y,w in pts]; right=[(x+w,y) for x,y,w in pts]
        p=curve(left,False); rr=right[::-1]; p.lineTo(*rr[0])
        for v in rr[1:]: p.lineTo(*v)
        p.close()
        with at(9,11): ink.C.drawPath(p,style('16214f55'))
        cel(p,'fffaea','ead2a4',None,(-11,0),4)
        rnd=Random(7); d=88
        while d<L-14:
            x,y,w=P(d); h=3.4*w/74; a=.6+.36*rnd.random()
            if int(d)%5==0: line(x-w*.74,y,x+w*.2,y,'ee4a45',h*2.1)
            else: line(x-w*.74,y,x-w*.74+w*1.44*a,y,'a08c9a',h)
            d+=13+(9 if rnd.random()<.16 else 0)
        x,y,w=P(0); text('* TERMS *',x,y+62,34,INK,'tall')
        rect(x-w-12,y-13,2*w+24,28,grad(0,y-13,0,y+15,'fffdf0',CREAM2),13,INK,4)
        for h in (-1,1): dot(x+h*(w+14),y,9,GOLD,INK,3)
        x,y,w=P(L); rect(x-w-7,y-18,2*w+14,40,grad(0,y-18,0,y+22,'fffdf0',CREAM2,'c9a97a'),18,INK,4)
        for h in (-1,1):
            ink.C.drawArc(sk.Rect.MakeLTRB(x+h*w-9,y-11,x+h*w+9,y+13),t*900%360,280,False,paint(INK,2.6))
        hand(344,238,-24,'grip',1,1.5,TAN,TAN2)
    vignette()

def s16(u,t,m):
    k=back(u*3.4+.2)
    with cam(262,390,1.04+.1*u,8-5*u):
        scene('red',4.5); lights(t,k=.26)
        for i in range(3):
            q=(t*1.1+i/3)%1; ink.C.drawArc(sk.Rect.MakeLTRB(432-50-110*q,300-50-110*q,432+50+110*q,300+50+110*q),-75,120,False,paint(alpha('fff3a8',1-q),8))
        girl(236,342,1.34,-2+1.5*sin(t*3),t,((-1,-74,238,'open',-60,48,None),(1,mix(120,132,k),mix(260,22,k),'grip',-84+7*sin(t*8),34,lambda:phone(True,t))),(0,0,7+3*sin(t*2.6)),
             m=m,smile=.7,lid=blink(t,.5),look=(.75,-.05) if u<.45 else (0,0),brows=(1.2,.8),turn=.25*(1-u),swing=sin(t*3)*.7,sweat=.3,blush=.8)
    motes(t); vignette()

def s17(u,t,m):
    with cam(270,370,1.05+.11*smooth(u),4-3*u):
        scene('teal',5); lights(t,k=.18)
        for i,(x,y,s,r) in enumerate(((78,214,1.05,-16),(462,196,1.25,14),(478,410,.8,22),(60,440,.75,-20))):
            qmark(x,y-10*sin(t*3+i),s*back(u*4+.3-i*.18) if u*4+.3-i*.18>0 else 0.01,r+6*sin(t*4+i),(GOLD,'ff7a59',CREAM,'ff9b6a')[i])
        host(268,350,1.42,0,t,((1,88,-62+5*sin(t*15),'point',-122+8*sin(t*15),70,None),(-1,-70,192,'grip',-62,46,mic)),
             (0,0,-9+2*sin(t*2)),m=m,grin=False,smile=-.35,lid=.88,look=(-.25+.2*sin(t*2),.05),brows=(.2,.2),uneven=1.7,turn=-.25,flop=.5+.5*sin(t*15),mw=26)
    vignette()

def s18(u,t,m):
    ring=exp(-5*max(0,u-.3))
    with cam(270,400,1.1-.07*ease(u*1.4),2-3*u):
        scene('hall',2)
        rect(20,96,196,680,'17335f',4,INK,5); rect(34,110,168,650,grad(34,0,202,0,'1d3f74','2d5c9c'),2)
        for y in (262,420,600): rect(34,y,168,12,'6fa8dc',0,INK,3)
        for i,(h,c) in enumerate(((84,'ff7a59'),(98,GOLD),(76,'36c2b4'),(92,'8f7bff'))): rect(44+i*24,262-h,22,h,c,3,INK,3); line(49+i*24,262-h+14,61+i*24,262-h+14,CREAM,3)
        cel(poly([(152,262),(160,238),(190,238),(198,262)]),GOLD,GOLD2,None,(-3,-3),3); gear(175,206,25,GOLD,t)
        cel(curve([(48,420),(48,360),(84,340),(120,360),(120,420)]),'ff6f91','c23a6b','ffb0c0',(-6,-5)); rect(58,386,52,28,'ff9ab0',6,INK,3)
        rect(138,352,46,60,CREAM,3,INK,3); star(161,382,17,'ee4a45',5,.45)
        path([(216,92),(276,62),(276,810),(216,776)],grad(216,0,276,0,'2f5ea3','74b3e4'),INK,5)
        rect(226,190,40,52,'ffe98a',2,INK,2.5); gear(246,216,14,'36c2b4',-t)
        path([(228,300),(264,290),(264,352),(228,356)],'d8c9ff',INK,2.5)
        def flip():
            with at(24,-2,1,90):
                rect(-20,-6,40,66,'ff6f91',9,INK,3.4); 
                with at(0,-6,1,-14): rect(-20,-62,40,60,'ff8fab',9,INK,3.4); rect(-13,-54,26,30,'c9f7ff',4,INK,2)
                line(15,-64,24,-92,INK,5)
        girl(304,366+4*sin(t*4)-14*ring*abs(sin(t*20)),1.36,2*sin(t*2.6),t,((1,104,66,'grip',-98+4*sin(t*7),46,flip),(-1,-116,184-m*20,'open',-118+10*sin(t*6),-34,None)),(0,0,7+3*sin(t*3)),teen=True,
             m=max(m,.16),smile=1,lid=blink(t,1.9),look=(.3,-.1),brows=(.9+.4*sin(t*5),.5),turn=.12,blush=1,mw=31,pup=1.05)
        g=max(0,sin(t*4)); star(330,440,38*g,'ffffff',4,.12,t)
        for i in range(3):
            q=(t*1.4+i/3)%1; ink.C.drawArc(sk.Rect.MakeLTRB(474-30-60*q,330-30-60*q,474+30+60*q,330+30+60*q),-70,110,False,paint(alpha('ff6f91',1-q),6))
    motes(t,'ffffff',14)
    # graduate's half of the call slides away
    e=smooth((u-.2)/.22)
    if e<1:
        a,b=mix(620,-190,e),mix(420,-60,e)-0
        p=poly([(-20,-20),(a,-20),(a-200,980),(-20,980)])
        with inside(p):
            scene('red',4.5)
            girl(mix(236,40,e),350,1.3,-2,t,((1,98,60,'grip',-96,46,lambda:phone(True,t)),),(0,0,6),m=m,smile=.8,lid=.85,brows=(.7,-.2),look=(.1,0),swing=sin(t*3)*.6)
        line(a,-20,a-200,980,INK,22); line(a,-20,a-200,980,GOLD,12)
    vignette('3a1430',.35)

SHOTS=(s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13,s14,s15,s16,s17,s18)

def draw(n,u,t,mouth):
    SHOTS[n](clip(u),t,clip(mouth))
