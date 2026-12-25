"""The Lift: art for eighteen shots. draw(n,u,t,mouth) paints one full-bleed 540x960 frame."""
import random
import ink
from ink import *
from ink import sk

PLUS=sk.BlendMode.kPlus
MULT=sk.BlendMode.kMultiply
DIFF=sk.ClipOp.kDifference

# ---------------------------------------------------------------- brush kit

@lru_cache(512)
def soft(c,sig,w=0,blend=None):
    p=sk.Paint(AntiAlias=True,Color=col(c),MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,sig))
    if w:
        p.setStyle(sk.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(sk.Paint.kRound_Cap); p.setStrokeJoin(sk.Paint.kRound_Join)
    if blend is not None: p.setBlendMode(blend)
    return p

def bloom(x,y,r,c,a=.5,ry=None):
    p=radial(0,0,r,alpha(c,a),alpha(c,a*.36),alpha(c,a*.09),alpha(c,0)); p.setBlendMode(PLUS)
    with at(x,y,1,0,(ry or r)/r): ink.C.drawCircle(0,0,r,p)

def beam(pts,sig,*g):
    p=grad(*g); p.setBlendMode(PLUS)
    if sig: p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,sig))
    ink.C.drawPath(poly(pts),p)

def poly(pts,close=True):
    p=sk.Path(); p.moveTo(*pts[0])
    for v in pts[1:]:
        if len(v)==2: p.lineTo(*v)
        elif len(v)==4: p.quadTo(*v)
        else: p.cubicTo(*v)
    if close: p.close()
    return p

def curve(pts,close=True):
    """Smooth path through points; a third truthy element makes that point a hard corner."""
    n=len(pts); p=sk.Path(); p.moveTo(*pts[0][:2])
    def tan(i):
        if len(pts[i])>2 or (not close and i in(0,n-1)): return 0,0
        a,b=pts[(i-1)%n],pts[(i+1)%n]
        return (b[0]-a[0])/6,(b[1]-a[1])/6
    for i in range(n if close else n-1):
        j=(i+1)%n; a,b=pts[i],pts[j]; s,e=tan(i),tan(j)
        p.cubicTo(a[0]+s[0],a[1]+s[1],b[0]-e[0],b[1]-e[1],b[0],b[1])
    if close: p.close()
    return p

def limb(pts,widths):
    """Tapered rounded tube along a smooth spine."""
    n=len(pts); spine=[]
    for i in range(n-1):
        a,b=pts[i],pts[i+1]; z=pts[max(0,i-1)]; c=pts[min(n-1,i+2)]
        for k in range(7+(i==n-2)):
            q=k/7
            f=lambda j:.5*(2*a[j]+(b[j]-z[j])*q+(2*z[j]-5*a[j]+4*b[j]-c[j])*q*q+(3*a[j]-z[j]-3*b[j]+c[j])*q**3)
            spine.append((f(0),f(1),mix(widths[i],widths[i+1],smooth(q))/2))
    L,R=[],[]; m=len(spine)
    for i,(x,y,w) in enumerate(spine):
        a,b=spine[max(0,i-1)],spine[min(m-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1]; d=sqrt(dx*dx+dy*dy) or 1
        L.append((x-dy/d*w,y+dx/d*w)); R.append((x+dy/d*w,y-dx/d*w))
        if i==0: ux,uy=dx/d,dy/d
    vx,vy=dx/d,dy/d; x,y,w=spine[-1]; X,Y,Q=spine[0]
    end=[(x-vy*w*cos(g)+vx*w*sin(g),y+vx*w*cos(g)+vy*w*sin(g)) for g in (pi/6,pi/3,pi/2,2*pi/3,5*pi/6)]
    start=[(X+uy*Q*cos(g)-ux*Q*sin(g),Y-ux*Q*cos(g)-uy*Q*sin(g)) for g in (pi/6,pi/3,pi/2,2*pi/3,5*pi/6)]
    return poly(L+end+R[::-1]+start)

def fill(p,c): ink.C.drawPath(p,style(c))
def ring(p,c,w=2): ink.C.drawPath(p,paint(c,w))

@contextmanager
def within(p):
    ink.C.save(); ink.C.clipPath(p,True)
    try: yield
    finally: ink.C.restore()

def cel(p,base,*lights,edge=None,lw=3):
    """Base fill plus hard-edged light or shadow bands, each (color,dx,dy) hugging the side it is pushed from."""
    fill(p,base)
    if lights:
        with within(p):
            for c,dx,dy in lights:
                q=sk.Path(p); q.offset(dx,dy)
                ink.C.save(); ink.C.clipPath(q,DIFF,True); ink.C.drawPaint(style(c)); ink.C.restore()
    if edge: ring(p,edge,lw)

@contextmanager
def cam(z=1,x=270,y=400,dx=0,dy=0,r=0):
    ink.C.save(); ink.C.translate(x+dx,y+dy); ink.C.rotate(r); ink.C.scale(z,z); ink.C.translate(-x,-y)
    try: yield
    finally: ink.C.restore()

@contextmanager
def blurred(sig):
    ink.C.saveLayer(None,sk.Paint(ImageFilter=sk.ImageFilters.Blur(sig,sig)))
    try: yield
    finally: ink.C.restore()

@contextmanager
def veil(a):
    ink.C.saveLayer(None,sk.Paint(Alphaf=clip(a)))
    try: yield
    finally: ink.C.restore()

B=70
plates={}
def plate(name,fn,sig=0):
    """Static backdrop rendered once at double density with a bleed margin for camera moves."""
    if name not in plates:
        s=sk.Surface((W+2*B)*2,(H+2*B)*2); old=ink.C; bind(s.getCanvas())
        try:
            ink.C.scale(2,2); ink.C.translate(B,B)
            if sig:
                with blurred(sig): fn()
            else: fn()
        finally: bind(old)
        plates[name]=s.makeImageSnapshot()
    ink.C.drawImageRect(plates[name],sk.Rect.MakeXYWH(-B,-B,W+2*B,H+2*B),sk.SamplingOptions(sk.FilterMode.kLinear))

@lru_cache(1)
def grain():
    import numpy as np
    g=np.random.default_rng(4).normal(128,34,(320,320)).clip(0,255).astype('uint8')
    a=np.full_like(g,255); im=sk.Image.fromarray(np.dstack([g,g,g,a]).copy(),sk.kRGBA_8888_ColorType)
    p=sk.Paint(Shader=im.makeShader(sk.TileMode.kRepeat,sk.TileMode.kRepeat),Alphaf=.15); p.setBlendMode(sk.BlendMode.kOverlay)
    return p

@lru_cache(8)
def vig(c,a):
    s=sk.GradientShader.MakeRadial((270,420),640,[col(alpha(c,0)),col(alpha(c,a*.25)),col(alpha(c,a))],[.42,.7,1])
    return sk.Paint(Shader=s)

def finish(t,c='02040a',a=.92):
    ink.C.drawRect(sk.Rect.MakeWH(W,H),vig(c,a))
    f=int(t*12); ox,oy=(f*97)%320,(f*57)%320
    ink.C.save(); ink.C.translate(-ox,-oy); ink.C.drawRect(sk.Rect.MakeXYWH(ox,oy,W,H),grain()); ink.C.restore()

def dust(t,c,n=26,seed=1,box=(0,120,540,560),rise=9):
    r=random.Random(seed); x0,y0,w,h=box
    for i in range(n):
        x,y,z,p=r.random()*w,r.random()*h,r.random(),r.random()*6.3
        x=x0+(x+sin(t*.6+p)*14)%w; y=y0+(y-t*rise*(.4+z))%h
        a=(.12+.5*z)*(.55+.45*sin(t*1.7+p))
        dot(x,y,.7+z*1.7,soft(alpha(c,round(a,1)),.4+round(z,1)*1.3))

def flick(t,seed=0):
    """Mostly steady lamp with short electrical dips."""
    v=sin(t*2.1+seed)+sin(t*5.3+seed*2)
    return 1-.45*(v>1.55)*(sin(t*47)>0)-.05*sin(t*31)

def ago(u,a,b): return clip((u-a)/(b-a))

INK='0b0a14'
AMB='ffb24a'
HOT='fff0c4'
MINT='9fe0c4'

# ---------------------------------------------------------------- the applicant

LIFT=dict(skin='c79274',sh='6d4350',deep='45293d',rim='ffd596',hair='1d1a2a',hi='4b5b7c',white='f3ead9',iris='5b3a26',lip='8d4a4c',line='170d16')
GLASS=dict(skin='86ab9b',sh='2f5450',deep='173534',rim='d2ffe9',hair='0a1719',hi='2f6a62',white='e6fff2',iris='0f2a26',lip='3f5a55',line='051012')
HALL=dict(skin='cf9874',sh='713e42',deep='4b2632',rim='ffcf88',hair='211a26',hi='6c5a68',white='f6ead5',iris='58351f',lip='934b47',line='190c12')

def eye(x,y,side,p,lid=0,gaze=(0,0),wide=1,pupil=1):
    w,h=27,21*wide; up=h*(1-lid)*1.42; dn=h*.82*(1-lid*.75)
    i,o=-side*w,side*w
    shape=poly([(x+i,y+5),(x+i*.6,y+5-up,x+o*.45,y+3-up,x+o,y-2),(x+o*.55,y-1+dn,x+i*.45,y+4+dn,x+i,y+5)])
    if lid<.93:
        fill(shape,p['white'])
        with within(shape):
            gx,gy=x+gaze[0]*12,y+gaze[1]*8; r=14.5
            dot(gx,gy,r,p['iris'],p['line'],2.5)
            ink.C.drawArc(sk.Rect.MakeLTRB(gx-r+4,gy-r+4,gx+r-4,gy+r-4),25,130,False,paint(p['rim'],2.4))
            dot(gx,gy,6.2*pupil,p['line']); dot(gx-5,gy-6,3.6,'ffffff'); dot(gx+5,gy+5,1.7,alpha(p['rim'],.9))
            path([(x-40,y-50),(x+40,y-50),(x+40,y+2-up*.62),(x,y+3-up*.95,x-40,y+2-up*.62)],alpha(p['deep'],.5))
    stroke([(x+i,y+5),(x+i*.6,y+5-up,x+o*.45,y+3-up,x+o,y-2)],p['line'],5.4)
    path([(x+o*.7,y-7-up*.32),(x+o*1.3,y-9),(x+o,y+1)],p['line'])
    stroke([(x+o*.86,y+4),(x+o*.45,y+1+dn,x+i*.3,y+4+dn)],alpha(p['line'],.75),2.2)
    stroke([(x+i*.7,y-9-up*.72),(x+i*.1,y-13-up*.98,x+o*.85,y-11-up*.62)],alpha(p['sh'],.9),2.4)

HAIR=[(-101,18),(-128,-56,-107,-122),(-120,-140,-124,-152),(-104,-150,-92,-158),(-72,-196,-28,-196),(-34,-208,-30,-220),(-8,-206,12,-206),(84,-204,108,-134),(122,-134,132,-126),(120,-112,118,-96),(122,-40,101,20),(99,-26,86,-60),(82,-86,66,-102),(64,-66,28,-44),(38,-74,24,-103),(8,-64,-34,-47),(-14,-78,-26,-104),(-46,-68,-82,-54),(-94,-28,-101,18)]
LONG=[(-104,70),(-136,-40,-112,-126),(-126,-140,-130,-156),(-106,-152,-94,-162),(-72,-202,-28,-200),(-36,-214,-30,-228),(-8,-210,14,-210),(88,-206,112,-134),(128,-134,138,-122),(124,-108,122,-92),(134,-20,106,74),(102,10,92,-52),(84,-84,62,-108),(66,-52,38,-22),(42,-66,26,-108),(-2,-66,-52,-30),(-26,-74,-34,-108),(-60,-66,-90,-44),(-98,6,-104,70)]

def face(x,y,s=1,r=0,p=LIFT,turn=0,gaze=(0,0),lid=0,worry=0,wide=1,grin=0,smile=0,gape=0,age=0,sweat=0,shade=1,pupil=1,t=0):
    """Front head; origin between the eyes, chin 152 below. shade=+1 puts the dark side on the right."""
    f=lambda X,k=1:X+turn*24*k*(1-(X/135)**2)
    with at(x,y,s,r):
        for e in(-1,1):
            q=curve([(e*92,-22),(e*113,-30),(e*117,0),(e*105,36),(e*92,40)])
            cel(q,p['sh'] if e==shade else p['skin'],edge=p['line'],lw=3.4)
            stroke([(e*98,-14),(e*110,-14,e*107,4),(e*102,10,e*103,22)],alpha(p['deep'],.8),2.6)
        j=1+.05*age
        head=curve([(-96,-60),(-97*j,14),(-84*j,76),(-44+turn*8,136),(turn*14,153),(44+turn*8,136),(84*j,76),(97*j,14),(96,-60),(60,-150),(-60,-150)])
        fill(head,p['skin'])
        with within(head):
            k=shade
            path([(f(k*4),-190),(f(k*14),-60),(f(k*30),-34,f(k*22),-12),(f(k*58),20,f(k*50),40),(f(k*70),70,f(k*30),104),(f(k*24),132,f(k*8),170),(k*170,170),(k*170,-190)],p['sh'])
            path([(f(k*70),-190),(k*84,-30),(k*92,30,k*66,90),(k*40,130,k*22,170),(k*170,170),(k*170,-190)],p['deep'])
            fill(poly([(-130,-160),(130,-160),(130,-52),(90,-40),(30,-18),(20,-70),(-32,-22),(-28,-74),(-84,-28),(-130,-20)]),alpha(p['deep'],.75))
            stroke([(-k*99,-30),(-k*100*j,20),(-k*86*j,80),(-k*48,136)],p['rim'],7)
            if p.get('blush',p is not GLASS): oval(f(-k*52),52,24,9,soft(alpha('e8705a',.22),6))
            if age:
                beard=poly([(-120,34),(-78,54),(-52,72),(f(0),62,52,72),(78,54),(120,34),(120,190),(-120,190)])
                with within(beard):
                    oval(turn*10,112,104,72,soft(alpha('1f1720',.55*age),9))
                    rr=random.Random(8)
                    for _ in range(330):
                        a,b=rr.uniform(-94,94),rr.uniform(56,152); g=rr.uniform(-1.5,1.5)
                        line(a,b,a+g,b+4.2,alpha('d8c9c0' if rr.random()<.16 else p['line'],.62*age),1.3)
                for e in(-1,1):
                    stroke([(f(e*22),23),(f(e*44),37,f(e*64),20)],alpha(p['deep'],.75*age),4)
                    stroke([(f(e*28),31),(f(e*46),44,f(e*60),30)],alpha(p['deep'],.45*age),2.4)
                    stroke([(f(e*26),58),(f(e*42),74,f(e*42),92)],alpha(p['deep'],.7*age),2.8)
            if grin>.15:
                for e in(-1,1):
                    stroke([(f(e*(34+32*grin)),46),(f(e*(62+26*grin)),60,f(e*(60+30*grin)),98)],alpha(p['line'],.6*grin),3.4)
                    stroke([(f(e*28),25),(f(e*48),34,f(e*66),20)],alpha(p['line'],.55*grin),2.6)
        ring(head,p['line'],4)
        n=f(0,1.35)
        path([(n+shade*4,8),(n+shade*20,46),(n+shade*13,55),(n-shade*7,54),(n+shade*2,44)],alpha(p['deep'],.75))
        stroke([(n-shade*9,52),(n-shade*2,60,n+shade*11,54)],p['line'],3)
        stroke([(n-shade*4,14),(n-shade*3,32)],alpha(p['rim'],.8),3)
        for e in(-1,1): eye(f(e*44),2,e,p,lid,gaze,wide,pupil)
        m=f(0,1.1)
        if grin>.02:
            g=grin; X=30+42*g; yl=98-30*g; top=100-2*g; low=106+34*g
            lips=poly([(m-X,yl),(m-X*.5,top+8,m,top+8),(m+X*.5,top+8,m+X,yl),(m+X*.62,low+4,m,low+4),(m-X*.62,low+4,m-X,yl)])
            fill(lips,p['line'])
            with within(lips):
                fill(poly([(m-X+5,yl+4),(m-X*.5,top+11,m,top+11),(m+X*.5,top+11,m+X-5,yl+4),(m+X*.6,low,m,low),(m-X*.6,low,m-X+5,yl+4)]),p['white'])
                stroke([(m-X,yl+7),(m-X*.5,mix(top,low,.62),m,mix(top,low,.62)),(m+X*.5,mix(top,low,.62),m+X,yl+7)],alpha(p['line'],.85),2.4)
                for i in range(-6,7):
                    a=i/6.4; line(m+X*a,top-34*g,m+X*a*.88,low+6,alpha(p['line'],.7),2)
            for e in(-1,1): stroke([(m+e*(X-3),yl+5),(m+e*(X+5),yl-3,m+e*(X+4),yl-11)],p['line'],4)
        elif gape>.04:
            o=gape; X=25-5*o; lo=101+34*o
            lips=poly([(m-X,99),(m-X*.6,92-3*o,m,93-3*o),(m+X*.6,92-3*o,m+X,99),(m+X*.8,lo,m,lo),(m-X*.8,lo,m-X,99)])
            fill(lips,'2a0c14')
            with within(lips):
                path([(m-30,84),(m+30,84),(m+30,98),(m,100,m-30,98)],p['white']); oval(m,lo+2,15,10,p['lip'])
            ring(lips,p['line'],3.4)
        else:
            d=smile*9; q=sin(t*17)*1.2*sweat
            stroke([(m-27,99-d+q),(m-10,98+d-q,m,99+d*.6),(m+12,99+d+q,m+27,99-d-q)],p['line'],4.6)
            stroke([(m-13,113),(m,118,m+13,113)],alpha(p['deep'],.75),3)
        fill(poly(LONG if age>.5 else HAIR),p['hair'])
        with within(poly(LONG if age>.5 else HAIR)):
            q=poly(LONG if age>.5 else HAIR); q.offset(shade*9,9); ink.C.save(); ink.C.clipPath(q,DIFF,True); ink.C.drawPaint(paint(p['rim'])); ink.C.restore()
            for a in((-92,-104,-70,-164,-16,-176),(-66,-92,-44,-146,2,-158),(22,-120,58,-146,88,-104),(30,-168,70,-164,94,-130),(-8,-116,4,-140,30,-150)):
                path([a[:2],(a[2],a[3],a[4],a[5]),(a[2]+9,a[3]+15,a[0],a[1])],p['hi'])
            if age>.5:
                for a in((-104,-6,-112,-60,-96,-100),(-97,20,-104,-20,-92,-70),(108,0,114,-54,100,-96)): stroke([a[:2],a[2:]],'a9a3ab',3.2)
        ring(poly(LONG if age>.5 else HAIR),p['line'],3.6)
        for e in(-1,1):
            i,o,b=f(e*20),f(e*74),-34-7*wide
            path([(i,b+4-15*worry),(f(e*44),b-13-4*worry,o,b+8*worry+2),(f(e*46),b-1-3*worry,i+e*1,b+14-14*worry)],p['line'])
        if sweat:
            for a,b,o in((-70,-46,0),(66,38,.45),(-79,40,.72)):
                q=(t*.42+o)%1; Y=b+44*q*q; d=clip(q*6)*clip((1-q)*5)
                path([(a,Y-11),(a+8,Y+1,a,Y+6),(a-8,Y+1,a,Y-11)],alpha('dff6ff',.85*d),alpha(p['line'],.6*d),1.6); dot(a-1.5,Y,1.4,alpha('ffffff',d))

SUIT=dict(base='26304d',sh='141a31',deep='0c1022',rim='8fb0cf',line='080a16',shirt='d9dcd8',shirtsh='7f8aa0',tie='b8322f',tiesh='6d1a2a')
GSUIT=dict(base='1c3a3c',sh='0f2528',deep='08181a',rim='a5e8d0',line='030c0e',shirt='b4d8c8',shirtsh='51786f',tie='3f5552',tiesh='1d2f2e')

def torso(x,y,s=1,p=SUIT,skin=LIFT,tight=0,pop=0,breath=0,shade=1,swallow=0,arms=True):
    """Suit from collar to hip, in the same units and origin as face()."""
    w=1+.13*tight
    with at(x,y,s):
        neck=poly([(-47,90),(-50,170),(-80,214),(80,214),(50,170),(47,90)])
        fill(neck,skin['sh'])
        with within(neck):
            k=shade; path([(-k*60,90),(-k*20,160),(-k*30,230),(-k*90,230)],skin['skin']); path([(-70,80),(70,80),(56,150),(0,196,-56,150)],skin['deep'])
            stroke([(-k*49,150),(-k*52,176)],skin['rim'],5)
            oval(0,178+swallow*-10,8,7,alpha(skin['deep'],.7))
        ring(neck,skin['line'],3.6)
        if arms:
            for e in(-1,1):
                short=60*tight
                arm=limb([(e*(182*w-6*tight),292),(e*(208*w-6*tight),410),(e*(210*w-8*tight),530),(e*(200*w-6*tight),660-short)],[96,90-6*tight,80-8*tight,70-8*tight])
                if tight:
                    wr=limb([(e*(200*w-6),560),(e*(198*w-6),690),(e*(194*w-6),770)],[42,46,58]); cel(wr,skin['skin'],(skin['sh'],-e*14,0),edge=skin['line'],lw=3.4)
                    cf=limb([(e*(202*w-6),565),(e*(201*w-6),610)],[62,60]); cel(cf,p['shirt'],(p['shirtsh'],-14,0),edge=p['line'],lw=3)
                cel(arm,p['base'],(p['sh'],-26*shade,0),(p['rim'],6*shade,4),edge=p['line'],lw=4)
                if tight:
                    for i in range(4): stroke([(e*(180*w),380+i*36),(e*(196*w),366+i*36,e*(218*w),376+i*37)],p['deep'],3.6)
        sw=(202+breath*3)*w
        for e in(-1,1): cel(poly([(0,640),(e*150*w,640),(e*140*w,1100),(e*24,1100),(e*8,740)]),p['sh'],(p['deep'],-30*shade,0),edge=p['line'],lw=4)
        coat=poly([(-74,196),(-120,226,-sw+34,236),(-sw,244,-sw+2,310),(-164*w,420,-(152+16*tight),500),(-154*w,610,-166*w,740),(166*w,740),(154*w,610,152+16*tight,500),(164*w,420,sw-2,310),(sw,244,sw-34,236),(120,226,74,196)])
        cel(coat,p['base'],(p['sh'],-60*shade,-6),(p['deep'],-22*shade,0),(p['rim'],0,6),edge=p['line'],lw=4.4)
        gap=26*tight*(1+pop*2.2)
        yb=430
        shirt=poly([(-64,194),(-52-gap*.5,300,-gap*.6-3,yb-8),(-min(58,gap*1.9*(.3+pop)+3),540,-min(66,gap*2.4*(.4+pop)+14),742),(min(66,gap*2.4*(.4+pop)+14),742),(min(58,gap*1.9*(.3+pop)+3),540,gap*.6+3,yb-8),(52+gap*.5,300,64,194)])
        fill(shirt,p['shirt'])
        with within(shirt):
            path([(shade*10,180),(shade*22,320),(shade*4,760),(shade*200,760),(shade*200,180)],p['shirtsh'])
            for i in range(3):
                if tight: stroke([(-60,330+i*48),(0,316+i*50,60,334+i*48)],alpha(p['shirtsh'],.9),3.4)
            sway=3*breath
            tie=poly([(-13,236),(13,236),(25+sway,380),(sway+2,418+24*tight),(-23+sway,380)])
            cel(tie,p['tie'],(p['tiesh'],-14*shade,0),edge=p['line'],lw=3)
            with within(tie):
                for i in range(5): line(-30,270+i*36,30,248+i*36,alpha(p['tiesh'],.9),6)
            ring(tie,p['line'],3)
            path([(-20,204),(20,204),(13,238),(-13,238)],p['tie'],p['line'],3); path([(4,206),(18,206),(12,236),(5,236)],p['tiesh'])
        ring(shirt,p['line'],3)
        for e in(-1,1):
            path([(e*2,206),(e*58,178),(e*74,198),(e*42,254)],p['shirt'] if e==-shade else p['shirtsh'],p['line'],3.6)
            path([(e*66,184),(e*112,222),(e*104,286),(e*126,300),(e*(60+gap),372,e*(gap*.7+3),yb-4),(e*(44+gap*.6),320,e*50,250)],p['sh'] if e==shade else p['base'],p['line'],3.8)
            stroke([(e*108,226),(e*101,284),(e*121,300)],alpha(p['rim'],.55 if e==-shade else .2),2.6)
            path([(e*76,520),(e*140,510),(e*142,528),(e*76,538)],p['sh'],p['line'],3)
        path([(-134,318),(-92,310),(-90,322),(-134,330)],p['shirt'],p['line'],2.6)
        if tight:
            for e in(-1,1):
                for i,(a,b) in enumerate(((70,-44),(98,-14),(92,20),(64,50))):
                    stroke([(e*(gap*.7+12),yb+b*.2),(e*(gap+a*.6),yb+b*.62,e*(gap+a),yb+b*1.5)],p['deep'],4.5-abs(b)*.02)
        if not pop:
            line(-gap*.7-7,yb,gap*.7+7,yb,p['line'],3)
            dot(gap*.7+5,yb,8.5,p['deep'],p['rim'],2.2)
        elif tight: stroke([(gap*.7,yb-6),(gap*.7+16,yb+4),(gap*.7+9,yb+17)],p['shirt'],2.4)

def backview(x,y,s=1,step=0,r=0,lit=AMB,prop=True,right=True):
    """Figure walking away from camera; origin at the feet, 440 units tall."""
    a,b=sin(step),sin(step+pi); rim=alpha(lit,.9); L='05060e'
    with at(x,y,s,r):
        for e,q in((-1,a),(1,b)):
            up=max(0,q); lift=up*34; X=e*(15-3*up)
            if up>.25: shoe=curve([(X-11,-lift-16),(X-12,-lift+4),(X-7,-lift+16),(X+7,-lift+16),(X+12,-lift+4),(X+11,-lift-16)])
            else: shoe=curve([(X-10,-16),(X-14+e*3,-3),(X-9+e*3,3),(X+9+e*3,3),(X+14+e*3,-3),(X+10,-16)])
            cel(shoe,'0c0a12',(rim,-e*3,0),edge=L,lw=2)
            leg=limb([(e*20,-226),(e*(20+3*up),-122-lift*.35),(X,-20-lift)],[47,36,25]); cel(leg,'12172e',('080a18',e*12,0),(rim,-e*2.4,0),edge=L,lw=2.2)
            stroke([(e*(12+3*up),-126-lift*.35),(e*24,-120-lift*.35,e*31,-128-lift*.35)],'070916',2)
        ink.C.save(); ink.C.translate(0,-abs(a)*6)
        for e,q in((-1,b),(1,a)):
            if e>0 and not right: continue
            arm=limb([(e*48,-338),(e*(62+abs(q)*3),-272),(e*(57+q*4),-206-q*11)],[31,26,20]); cel(arm,'171d38',('0b0e20',e*10,0),(rim,-e*2.6,1),edge=L,lw=2.4)
            hx,hy=e*(56+q*4),-196-q*11
            cel(limb([(hx,hy-8),(hx,hy+2)],[17,16]),'c9c6bd',edge=L,lw=1.8); cel(limb([(hx,hy+4),(hx+e*1,hy+16),(hx-e*2,hy+25)],[16,18,12]),'8a5a50',('3f2433',e*7,0),(rim,-e*2,0),edge=L,lw=2)
            if e>0 and prop:
                with at(hx,hy+28,1,q*6):
                    stroke([(-11,2),(-9,-9),(9,-9),(11,2)],L,5); rect(-32,0,64,46,'431c20',5,L,2.4); rect(-32,0,64,13,'5c2a2d',5); rect(-5,9,10,8,'d8a95c',1.5,L,1.4); line(31,5,31,41,rim,2.2)
        coat=poly([(-19,-360),(-36,-356,-50,-348),(-62,-338,-60,-312),(-50,-272,-46,-250),(-50,-220,-53,-190),(0,-183,53,-190),(50,-220,46,-250),(50,-272,60,-312),(62,-338,50,-348),(36,-356,19,-360)])
        cel(coat,'1c2443',('0f1429',18,0),('0f1429',-18,0),(rim,3,2.4),(rim,-3,2.4),edge=L,lw=2.6)
        stroke([(0,-350),(2,-290),(0,-250)],'0a0d1d',2); line(0,-228,0,-188,L,2.6)
        for e in(-1,1): stroke([(e*40,-334),(e*28,-300,e*31,-262)],'0a0d1d',2.2); stroke([(e*8,-258),(e*24,-252,e*40,-262)],'0a0d1d',1.8)
        path([(-13,-380),(13,-380),(17,-354),(0,-350,-17,-354)],'6b4148',L,2.2); path([(-18,-361),(0,-355,18,-361),(20,-352),(0,-346,-20,-352)],'c9c6bd',L,1.8)
        for e in(-1,1): oval(e*28,-394,5.6,9,'a06a58',L,2.2); line(e*31.6,-399,e*31.6,-390,rim,2)
        h=poly([(-19,-368),(-31,-386,-29,-408),(-35,-411,-36,-418),(-27,-419,-24,-424),(-11,-440,2,-437),(7,-443,12,-446),(13,-440,18,-436),(32,-427,29,-405),(32,-386,20,-368),(14,-374,9,-364),(3,-373,-3,-363),(-9,-373,-19,-368)])
        cel(h,'17141f',(rim,3,1.6),(rim,-3,1.6),edge=L,lw=2.4)
        for q in((-14,-426,-19,-404,-11,-383),(3,-430,2,-404,5,-381),(15,-422,19,-402,13,-384)): stroke([q[:2],q[2:]],'342f4a',2.2)
        ink.C.restore()

# ---------------------------------------------------------------- hands

def finger(pts,ws,p,edge=3.4,shadow=(0,-9),nail=None,polish=None):
    q=limb(pts,ws); cel(q,p['skin'],(p['sh'],*shadow),edge=p['line'],lw=edge)
    if nail:
        a,b=pts[-1],pts[-2]; d=sqrt((a[0]-b[0])**2+(a[1]-b[1])**2); ux,uy=(a[0]-b[0])/d,(a[1]-b[1])/d; w=ws[-1]
        from math import atan2,degrees
        with at(a[0],a[1],w/34,degrees(atan2(uy,ux))):
            q=curve([(-14,-9),(6,-10),(14*nail,0),(6,10),(-14,9),(-18,0)]); fill(q,polish or alpha(p['rim'],.75)); ring(q,alpha(p['line'],.7),1.8); line(-9,-4,4,-5,alpha('ffffff',.65),2)

def sleeve(pts,ws,p,k=(0,-26)):
    q=limb(pts,ws); cel(q,p['base'],(p['sh'],*k),(p['rim'],0,6),edge=p['line'],lw=4.4)

def pointing(x,y,s=1,r=0,p=LIFT,suit=SUIT):
    """Fist with index extended; fingertip at origin, forearm runs toward +x."""
    with at(x,y,s,r):
        sleeve([(330,46),(450,70),(760,130)],[146,164,190],suit)
        cuff=limb([(302,42),(342,48)],[128,132]); cel(cuff,suit['shirt'],(suit['shirtsh'],0,-36),edge=suit['line'],lw=4)
        for i in range(2): dot(382,72+i*26,7,suit['deep'],suit['rim'],2)
        back=curve([(118,-26),(180,-40),(260,-26),(312,-8),(318,92),(250,112),(170,108),(126,74)])
        cel(back,p['skin'],(p['sh'],0,-34),(p['rim'],0,6),edge=p['line'],lw=4)
        for i,(a,b,w) in enumerate(((112,84,42),(106,58,45),(104,30,47))):
            finger([(210,b+6),(140,b-6),(a,b+2),(128,b+16)],[w,w,w-3,w-10],p,4,(0,-14))
        finger([(196,6),(120,-10),(62,-2),(16,0)],[56,46,40,31],p,4,(0,-14),nail=1)
        for a in(66,124): stroke([(a,-16),(a+4,-8,a+1,0)],alpha(p['deep'],.65),2.6)
        finger([(262,74),(208,70),(158,50)],[54,46,36],p,4,(0,-15),nail=.9)
        stroke([(150,-22),(190,-30,240,-18)],alpha(p['rim'],.9),4)

def grabbing(x,y,s=1,r=0,p=LIFT,suit=SUIT,curl=0,shake=0,fan=1):
    """Back of an open hand, wrist at origin, fingers up; curl folds the fingertips over an edge."""
    with at(x,y,s,r):
        sleeve([(0,60),(-14,190),(-50,460)],[122,150,200],suit,(-34,0))
        cel(limb([(0,18),(-3,62)],[104,110]),suit['shirt'],(suit['shirtsh'],-30,0),edge=suit['line'],lw=4)
        finger([(-20,-20),(-62,-62),(-92,-98),(-104,-136+20*curl)],[54,44,37,29],p,4,(-11,0),nail=1)
        for i,(a,X,L) in enumerate(((-44,-60,128),(-13,-22,152),(18,16,142),(44,54,112))):
            q=shake*(1 if i%2 else -1)*2; X*=fan
            finger([(a*.8,-90),(X,-146),(X*1.25+q,-146-L*.45),(X*1.36+12*curl+q,-146-L*(.92-.28*curl))],[46,42,38,29],p,4,(-11,0),nail=1)
        palm=curve([(-46,20),(-54,-40),(-62,-104),(-40,-136),(0,-144),(38,-136),(62,-104),(58,-40),(44,20)])
        fill(palm,p['skin'])
        with within(palm):
            path([(14,40),(30,-40),(24,-150),(90,-150),(90,40)],p['sh'])
            for X in(-24,2,26): stroke([(X,-122),(X*.7,-70,X*.5,-30)],alpha(p['deep'],.45),4)
            stroke([(-49,20),(-58,-40),(-64,-104)],p['rim'],7)
        stroke([(-46,20),(-54,-40),(-62,-104)],p['line'],4); stroke([(44,20),(58,-40),(62,-104)],p['line'],4)
        for X in(-44,-12,20,46): stroke([(X-9,-128),(X,-136,X+9,-128)],alpha(p['deep'],.8),3)

# ---------------------------------------------------------------- the lift

def brushed(x,y,w,h,a,b,c,seed=1,vertical=False):
    rect(x,y,w,h,grad(x,y,x+w*.6,y+h,a,b,c,b,a)); r=random.Random(seed)
    for _ in range(int((w if vertical else h)*1.1)):
        q=alpha('ffffff' if r.random()<.5 else '000000',r.choice((.03,.05,.08)))
        if vertical: X=x+r.random()*w; Y=y+r.random()*h; line(X,Y,X,min(y+h,Y+r.uniform(60,h)),q,1)
        else: Y=y+r.random()*h; X=x+r.random()*w; line(X,Y,min(x+w,X+r.uniform(60,w)),Y,q,1)

def disc_button(x,y,r,label,lit=0,press=0,dim=1):
    if lit: bloom(x,y,r*3.4,'ff8a1e',.5*lit); bloom(x,y,r*1.9,AMB,.5*lit)
    dot(x+3,y+9,r*1.2,soft('000000aa',9))
    dot(x,y,r*1.2,grad(x-r,y-r,x+r,y+r,'cda86a','5b4326','241a16','7a5c34')); dot(x,y,r*1.2,None,'0a0808',3)
    dot(x,y,r*1.03,'0b0909')
    k=1-.05*press; y+=4*press
    dot(x,y,r*.95*k,radial(x-r*.2,y-r*.35,r*1.6,'4b4745','282527','131116'))
    if lit: dot(x,y,r*.95*k,radial(x,y,r,alpha('fff3cf',lit),alpha('ffc257',lit),alpha('e0711a',lit)))
    dot(x,y,r*.83*k,None,alpha('ffe9b0' if lit else '8d7a5e',.55),2)
    ink.C.drawArc(sk.Rect.MakeLTRB(x-r*.88,y-r*.88,x+r*.88,y+r*.88),200,80,False,paint(alpha('ffffff',.45*dim),3))
    sz=r*1.12; Y=y+sz*.36
    text(label,x+1.5,Y+2.5,sz,'000000aa','tall')
    text(label,x,Y,sz,'3b1606' if lit>.4 else 'c8b48e','tall')

def board(x,y,g,r):
    """Neighbours of the 30 button at (x,y), on the same grid as the full panel."""
    plate('board',lambda:brushed(-B-60,-B-60,W+2*B+120,H+2*B+120,'1e1816','443529','65492f',12))
    for i,j,k in((0,-2,'62'),(1,-2,'54'),(0,-1,'46'),(1,-1,'38'),(1,0,'22'),(0,1,'14'),(1,1,'6')): disc_button(x+i*g,y+j*g,r,k,dim=.5)

def screw(x,y,a=20,r=8):
    dot(x+1,y+3,r+1,'00000099'); dot(x,y,r,grad(x-r,y-r,x+r,y+r,'c9a970','4a3722')); dot(x,y,r,None,'140f0c',1.6)
    line(x-cos(a)*r*.7,y-sin(a)*r*.7,x+cos(a)*r*.7,y+sin(a)*r*.7,'140f0c',2.6)

def wallplate(tone=('1b2f31','0e1c20','050b10'),trim='8b6a3b'):
    rect(-B,-B,W+2*B,H+2*B,grad(0,0,0,H,*tone))
    for i in range(-1,5):
        x=i*136-6
        rect(x,-B,128,560,grad(x,0,x+128,0,alpha('000000',.45),alpha('4f8076',.22),alpha('000000',.4)),3)
        rect(x+12,30,104,440,None,4,alpha(trim,.55),2.4); rect(x+19,37,90,426,None,3,alpha(trim,.25),1.4)
        for k in range(7): line(x+64,250,x+64+(k-3)*15,60,alpha(trim,.17),1.6); line(x+64,250,x+64+(k-3)*15,440,alpha(trim,.17),1.6)
        line(x+129,-B,x+129,H,'02060a',4)
    rect(-B,498,W+2*B,15,grad(0,498,0,514,'f1cf8a','96703a','33230f'),6); rect(-B,518,W+2*B,20,soft('000000aa',8))
    rect(-B,560,W+2*B,500,grad(0,560,0,960,alpha('000000',.1),'020509'))

def car(x,y,w,h,flash=1,shaft=False,t=0):
    """Interior seen through the opening."""
    ink.C.save(); ink.C.clipRect(sk.Rect.MakeXYWH(x,y,w,h),True)
    a,b,c,d=x+w*.2,y+h*.1,x+w*.8,y+h*.84
    if not shaft:
        rect(x,y,w,h,'0d1d1e')
        path([(x,y),(a,b),(a,d),(x,y+h)],grad(x,0,a,0,'35635a','1a3a38')); path([(x+w,y),(c,b),(c,d),(x+w,y+h)],grad(x+w,0,c,0,'2b554e','153230'))
        rect(a,b,c-a,d-b,grad(0,b,0,d,'8fcbb0','427a6d','1b3f3d')); path([(x,y),(x+w,y),(c,b),(a,b)],'b9e6cb'); path([(x+w*.18,y),(x+w*.82,y),(c-w*.1,b-4),(a+w*.1,b-4)],'fbfff0')
        path([(a,d),(c,d),(x+w,y+h),(x,y+h)],grad(0,d,0,y+h,'17302f','3f6e60'))
        for i in range(1,4): line(mix(a,c,i/4),b,mix(a,c,i/4),d,alpha('0d2a2a',.55),2); rect(mix(a,c,(i-1)/4)+5,b+16,(c-a)/4-10,(d-b)*.5,None,2,alpha('e9d59a',.4),1.4)
        line(a,mix(b,d,.66),c,mix(b,d,.66),'f3dc9a',4); line(x,mix(y,y+h,.7),a,mix(b,d,.66),'c7a45d',5); line(x+w,mix(y,y+h,.7),c,mix(b,d,.66),'c7a45d',5)
        rect(c+w*.055,mix(b,d,.36),w*.07,h*.2,'221a14',2,'e2bd74',1.6)
        for i in range(4):
            for j in range(2): dot(c+w*.075+j*w*.03,mix(b,d,.36)+13+i*h*.043,2.6,'ffb24a' if i==1 and j==0 else '8c7a5c')
        if flash<1: rect(x,y,w,h,alpha('020a0c',(1-flash)*.8))
    else:
        rect(x,y,w,h,'04070c')
        for i in range(24):
            for j in range(9): rect(x+j*w/8-(i%2)*w/16+1,y+i*h/22,w/8-2,h/22-2,alpha(('101a22','0c141c','142029')[(i*3+j)%3],.9))
        rect(x,y,w,h,grad(0,y,0,y+h,alpha('02040a',.35),alpha('02040a',.55),'010206'))
        for X in(x+w*.13,x+w*.87): rect(X-6,y,12,h,grad(X-6,0,X+6,0,'0a0f16','3c4d58','0a0f16')); 
        for i in range(6): line(x+w*.1,y+30+i*78,x+w*.17,y+30+i*78,'4c5a60',4); line(x+w*.83,y+30+i*78,x+w*.9,y+30+i*78,'4c5a60',4)
        for i,X in enumerate((.42,.47,.55)):
            q=sin(t*1.6+i)*5; stroke([(x+w*X,y),(x+w*X+q,y+h*.5,x+w*X+q*.4,y+h)],'010206',6); stroke([(x+w*X-1,y),(x+w*X+q-1,y+h*.5,x+w*X+q*.4-1,y+h)],'53656e',1.6)
    ink.C.restore()

def door(x,y,w,h,side,warm=1):
    """One engraved leaf; side=-1 is the left leaf with its meeting edge on the right."""
    ink.C.save(); ink.C.clipRect(sk.Rect.MakeXYWH(x,y,w,h),True)
    e=x+w if side<0 else x
    rect(x,y,w,h,grad(e+side*w,0,e,0,'141a24','3a3a40','6c5b45','3a3130'))
    for i in range(9):
        g=i*pi/16; line(e,y+h*.5,e+side*cos(g)*600,y+h*.5-sin(g)*600,alpha('d8a95c',.5),2.2); line(e,y+h*.5,e+side*cos(g)*600,y+h*.5+sin(g)*600,alpha('0a0a10',.55),2.2)
    for R in(46,62,118,126): dot(e,y+h*.5,R,None,alpha('e0b264',.6),2.4)
    dot(e,y+h*.5,46,'2b2529','d8a95c',2.6)
    rect(x+7,y+8,w-14,h-16,None,2,alpha('e0b264',.45),2)
    rect(x,y,w,h,grad(0,y,0,y+h,alpha('000000',.15),alpha('000000',0),alpha('02040a',.6)))
    ink.C.restore(); line(e,y,e,y+h,alpha(HOT,.9*warm),3.4)

def lobby():
    rect(-B,-B,W+2*B,H+2*B,grad(0,-B,0,720,'0b1322','15233a','0d1626'))
    for i in range(-1,6):
        for j in range(-1,7):
            x,y=i*108-26,j*106-20; rect(x+1.5,y+1.5,105,103,alpha(('1c2c45','18263d','213450')[(i*2+j)%3],.75),2)
            r=random.Random(i*9+j); a,b=r.uniform(0,90),r.uniform(0,90); stroke([(x+a,y+4),(x+b,y+45,x+r.uniform(10,95),y+99)],alpha('5d7fa3',.16),2)
    path([(-B,672),(W+B,672),(W+B,H+B),(-B,H+B)],grad(0,672,0,H,'15203a','070b16'))
    for i in range(-14,15): line(270+i*42,672,270+i*150,H+B,alpha('000000',.5),2)
    for i in range(8): y=672+i*i*7.2+i*5; line(-B,y,W+B,y,alpha('000000',.5),2)
    for i in range(-14,14):
        for k in range(7):
            if (i+k)%2: continue
            f=lambda z:z*z*7.2+z*5
            g=lambda I,Y:270+I*(42+108*Y/358)
            y0,y1=f(k),f(k+1); path([(g(i,y0),672+y0),(g(i+1,y0),672+y0),(g(i+1,y1),672+y1),(g(i,y1),672+y1)],alpha('3a5578',.2))
    rect(-B,660,W+2*B,13,'0a0f1c'); line(-B,660,W+B,660,alpha('c99b56',.6),2)
    for e in(-1,1):
        x=270+e*196-26; rect(x,-B,52,734,grad(x,0,x+52,0,'0b1120','2d3f5d','121b2e'))
        for i in range(4): line(x+9+i*11.5,-B,x+9+i*11.5,664,'070b15',3); line(x+11.5+i*11.5,-B,x+11.5+i*11.5,664,alpha('7793b5',.3),1.2)
        rect(x-7,628,66,38,'111a2c',2,'a57e45',2)
    # stepped surround
    for i,(a,c) in enumerate((('1b1512','6f5230'),('2a1f17','a37a42'),('130f12','e2b468'))):
        q=(34,22,10)[i]; path([(130-q,664),(130-q,226-q),(166-q,190-q-(2-i)*8),(374+q,190-q-(2-i)*8),(410+q,226-q),(410+q,664)],a,c,2.6)
    path([(150,222),(166,196),(374,196),(390,222)],'0c0a0e')

def dial(x,y,r,val,label=None,lo=22,hi=30,blank=False,t=0,glowa=1):
    box=sk.Rect.MakeLTRB(x-r,y-r,x+r,y+r)
    bloom(x,y-r*.3,r*2,'ff9a35',.28*glowa)
    p=sk.Path(); p.moveTo(x-r,y); p.arcTo(box,180,180,False); p.close()
    fill(p,radial(x,y,r,'5a3512','2a170d','120b0d')); 
    with within(p): bloom(x,y,r*1.02,AMB,.62*glowa)
    ring(p,'0a0709',r*.12); ring(p,'e3b566',r*.055)
    for i in range(9):
        g=pi+(i+.5)*pi/9; c,s=cos(g),sin(g); line(x+c*r*.8,y+s*r*.8,x+c*r*.91,y+s*r*.91,HOT,max(1.6,r*.026))
        if not blank: 
            on=abs(val-(lo+i))<.5; text(lo+i,x+c*r*.64,y+s*r*.64+r*.06,r*.17,'ffffff' if on else 'd99a4c','tall')
    g=pi+(clip((val-lo)/(hi-lo))*8+.5)*pi/9 if not blank else pi*1.5+sin(t*2.7)*.95
    c,s=cos(g),sin(g); path([(x+c*r*.86,y+s*r*.86),(x-s*r*.045,y+c*r*.045),(x+s*r*.045,y-c*r*.045)],'ff4a2c','2a0806',1.4)
    dot(x,y,r*.1,'e3b566','1a0f0a',2)

# ---------------------------------------------------------------- scratched lettering

GLYPH={'D':[[(0,0),(.05,1)],[(-.04,0),(.4,.08),(.62,.36),(.6,.68),(.36,.93),(-.03,1)]],'O':[[(.36,-.02),(.08,.14),(0,.52),(.1,.88),(.34,1.01),(.58,.84),(.65,.46),(.54,.12),(.3,.0)]],'N':[[(.02,1),(0,.02),(.62,.98),(.6,0)]],
"'":[[(.1,-.04),(.04,.24)]],'T':[[(-.02,.04),(.7,0)],[(.34,.02),(.31,1)]],'L':[[(.04,0),(0,.97),(.56,1)]],'E':[[(.58,.02),(.02,0),(0,1),(.6,.97)],[(0,.5),(.46,.46)]],
'H':[[(0,0),(.03,1)],[(.6,0),(.62,1.02)],[(0,.5),(.62,.46)]],'R':[[(0,1),(.02,0),(.58,.2),(.04,.52),(.62,1.02)]],'S':[[(.6,.08),(.3,-.02),(.05,.14),(.08,.38),(.5,.56),(.6,.78),(.34,1),(-.02,.9)]],'C':[[(.62,.1),(.32,-.01),(.07,.2),(0,.56),(.12,.88),(.36,1),(.64,.88)]]}

def scratch(word,x,y,h,done=1,seed=3,hot=1,wd=.62):
    r=random.Random(seed); n=sum(ch!=' ' for ch in word); i=0; tip=None
    adv=lambda ch:(.3 if ch in" '" else .78)*h*wd/.62
    x-=sum(map(adv,word))*.5-.06*h
    for ch in word:
        if ch==' ': x+=adv(ch); continue
        q=clip(done*n-i); i+=1; tilt=r.uniform(-.05,.05); lift=r.uniform(-.04,.04)*h
        segs=[]
        for s in GLYPH[ch]:
            for a,b in zip(s,s[1:]): segs.append([(x+(k[0]*wd/.62+tilt*(1-k[1]))*h,y+k[1]*h+lift) for k in(a,b)])
        m=len(segs)
        for j,(a,b) in enumerate(segs):
            z=clip(q*m-j); jit=[(r.uniform(-3.4,3.4),r.uniform(-3.4,3.4),r.uniform(-.1,.02),r.uniform(1.0,1.12)) for _ in range(4)]
            if z<=0: continue
            e=(mix(a[0],b[0],z),mix(a[1],b[1],z)); tip=e
            line(*a,*e,'050304',h*.15); line(a[0]+1.4,a[1]+2.2,e[0]+1.4,e[1]+2.2,alpha('ffd9a0',.55*hot),h*.06)
            line(a[0]-1,a[1]-1,e[0]-1,e[1]-1,alpha('fff4dc',.92*hot),h*.062)
            for dx,dy,s0,s1 in jit:
                line(mix(a[0],e[0],s0)+dx,mix(a[1],e[1],s0)+dy,mix(a[0],e[0],s1)+dx,mix(a[1],e[1],s1)+dy,alpha('f7d9ac',.5*hot),1.3)
        x+=adv(ch)
    return tip

def metal(seed=5):
    brushed(-B,-B,W+2*B,H+2*B,'1a1716','3c3129','584534',seed)
    r=random.Random(seed)
    for _ in range(16): oval(r.uniform(0,540),r.uniform(0,960),r.uniform(20,90),r.uniform(12,50),soft(alpha(r.choice(('0a0706','6b4d30','23302c')),.25),18))
    for _ in range(46):
        x,y,g=r.uniform(-40,560),r.uniform(-40,900),r.uniform(-.7,.7); L=r.uniform(10,70); line(x,y,x+cos(g)*L,y+sin(g)*L,alpha('e4c79a',r.uniform(.08,.28)),1)

# ---------------------------------------------------------------- the recruiter

ROOM=dict(skin='e2c3b0',sh='8a4c56',deep='4d2036',rim='ffdca0',line='16070f')

def recruiter(x,y,s=1,r=0,bow=0,mouthv=0,smile=.3,glint=0,lens=None,t=0,show=True,body=True):
    """Severe bob, blank lenses; same head units as face()."""
    p=ROOM
    with at(x,y,s):
        if body:
            dress=poly([(-54,214),(-96,238,-156,252),(-204,266,-212,340),(-232,520,-250,760),(250,760),(232,520,212,340),(204,266,156,252),(96,238,54,214)])
            cel(dress,'3a0f22',('200713',-70,0),('ff9f62',5,5),edge=p['line'],lw=4.4)
            for i in range(5): stroke([(-70+i*26,330),(-88+i*36,500,-104+i*46,760)],alpha('12030b',.6),4)
            neck=poly([(-35,100),(-38,190),(-62,240),(62,240),(38,190),(35,100)]); cel(neck,p['sh'],(p['skin'],20,0),(p['rim'],4,0),edge=p['line'],lw=3.6)
            path([(-60,150),(60,150),(40,186),(0,206,-40,186)],alpha(p['deep'],.8))
            col_=poly([(-46,192),(0,212,46,192),(66,246),(0,276,-66,246)]); cel(col_,'541731',('2b0a1b',-34,0),(p['rim'],3,4),edge=p['line'],lw=3.6)
            dot(0,248,13,'d49b45',p['line'],3); dot(0,248,7,'0c0509'); dot(-3,245,2.4,'fff2cc')
    with at(x,y+bow*46,s,r,s*(1-.1*bow)):
        back=curve([(-112,120,1),(-126,20),(-122,-90),(-70,-176),(0,-190),(70,-176),(122,-90),(126,20),(112,120,1),(60,136),(-60,136)]); fill(back,'0d0710'); ring(back,p['line'],4)
        head=curve([(-80,-60),(-82,20),(-68,86),(-32,146),(0,166),(32,146),(68,86),(82,20),(80,-60),(40,-140),(-40,-140)])
        fill(head,p['skin']); d=bow*26
        with within(head):
            path([(8,-190),(14,0),(34,40,24,74),(40,100,10,180),(150,180),(150,-190)],p['sh']); path([(56,-190),(60,20),(56,90,20,176),(150,176),(150,-190)],p['deep'])
            rect(-100,-60,200,26,alpha(p['deep'],.7))
            stroke([(-80,20),(-68,86),(-34,144)],p['rim'],6)
            for e in(-1,1): path([(e*70,52),(e*46,80,e*36,118),(e*56,92,e*76,76)],alpha(p['deep'],.45))
        ring(head,p['line'],4)
        path([(3,30+d),(15,62+d),(8,70+d),(-7,68+d),(1,58+d)],alpha(p['deep'],.7)); stroke([(-8,67+d),(0,74+d,10,68+d)],p['line'],2.8)
        o=clip(mouthv); X=27+9*smile-5*o; my=104+d*.7; up=9*smile; lo=my+10+26*o
        lips=poly([(-X,my-up),(-12,my-9-3*o,-5,my-8-3*o),(0,my-4-3*o,5,my-8-3*o),(12,my-9-3*o,X,my-up),(X*.62,lo+5,0,lo+6),(-X*.62,lo+5,-X,my-up)])
        fill(lips,'b3152f')
        with within(lips):
            path([(0,my-20),(X+9,my-20),(X+9,lo+20),(6,lo+20)],'6f0b26')
        inner=poly([(-X+5,my-up+2),(-8,my-1,0,my),(8,my-1,X-5,my-up+2),(X*.5,my+4+22*o,0,my+4+23*o),(-X*.5,my+4+22*o,-X+5,my-up+2)]); fill(inner,'14030a')
        if o>.12:
            with within(inner): path([(-40,my-12),(40,my-12),(36,my+5+3*o),(0,my+8+3*o,-36,my+5+3*o)],'fbeede'); [line(i*9,my-9,i*8.6,my+8+3*o,alpha('7d4a4c',.65),1.4) for i in range(-3,4)]
        ring(lips,p['line'],2.6); line(-10,lo+1,2,lo+2,alpha('ffc0b0',.8),2.6)
        for e in(-1,1):
            q=curve([(e*92,-78),(e*78,-46),(e*80,30),(e*78,112),(e*96,130,1),(e*116,118,1),(e*127,20),(e*120,-90)])
            cel(q,'120a17',(('7f4a4a' if e<0 else '3b2132'),6 if e<0 else -5,4),edge=p['line'],lw=3.6)
            for k in(0,1): stroke([(e*(94+k*12),-40),(e*(90+k*14),30,e*(94+k*12),104)],alpha('4b2f45',.9),2.6)
        bang=curve([(-104,-66),(-116,-110),(-64,-178),(0,-192),(64,-178),(116,-110),(104,-66),(84,-52,1),(0,-46),(-84,-52,1)]); cel(bang,'120a17',('7f4a4a',5,5),edge=p['line'],lw=3.6)
        for i in range(-6,7): stroke([(i*13,-52),(i*15,-110,i*8,-166)],alpha('3a2437',.8),2)
        path([(-90,-112),(-44,-133,0,-134),(20,-134,40,-130),(20,-126,0,-125),(-44,-123,-90,-112)],'6e4258')
        path([(58,-126),(76,-121,90,-110),(74,-115,56,-119)],'6e4258')
        for e in(-1,1):
            gx,gy=e*41,4+d; q=sk.Path(); q.addOval(sk.Rect.MakeLTRB(gx-35,gy-33,gx+35,gy+33))
            dot(gx,gy+4,37,soft(alpha('200510',.5),4))
            fill(q,grad(gx-30,gy-30,gx+30,gy+30,'3b1a2c','190711'))
            with within(q):
                if lens: 
                    ink.C.save(); ink.C.translate(gx,gy); lens(e); ink.C.restore()
                elif glint<.95:
                    dot(gx-2,gy+2,17,'f7e4d2'); dot(gx-2,gy+3,9,'16060e'); dot(gx-5,gy,2.8,'ffffff'); rect(gx-36,gy-36,72,24,alpha('16070f',.88))
                if glint:
                    rect(gx-40,gy-40,80,80,grad(gx-30,gy-34,gx+30,gy+34,alpha('fffbe8',glint),alpha('ffd68a',glint),alpha('ff9f4e',glint)))
                    path([(gx-34,gy+22),(gx+16,gy-36),(gx+30,gy-36),(gx-24,gy+36)],alpha('ffffff',.75*glint))
                else: path([(gx-34,gy+14),(gx+4,gy-36),(gx+14,gy-36),(gx-28,gy+26)],alpha('ffe2b0',.3))
            ring(q,p['line'],8); ring(q,'d7a353',3.6)
            if glint: bloom(gx,gy,92,'ffc06a',.34*glint)
        stroke([(-7,2+d),(0,-5+d,7,2+d)],p['line'],8); stroke([(-7,2+d),(0,-5+d,7,2+d)],'d7a353',3.6)

def nails(x,y,s=1,r=0,spread=1):
    """Recruiter's hand from above, fingertips toward -y, long red nails."""
    p=ROOM
    with at(x,y,s,r):
        cel(limb([(0,130),(16,250),(60,480)],[104,138,190]),'3a0f22',('200713',-44,0),('ff9f62',5,0),edge=p['line'],lw=4.4)
        cel(limb([(0,112),(2,140)],[84,92]),'541731',('2b0a1b',-24,0),edge=p['line'],lw=3.8)
        finger([(-26,40),(-70,0),(-92,-44)],[44,34,24],p,3.6,(-9,0),1.9,'b3152f')
        for a,X,L in((-32,-52,142),(-10,-18,168),(12,16,160),(32,48,126)):
            finger([(a,10),(X*.9*spread,-L*.42),(X*1.16*spread,-L*.75),(X*1.2*spread,-L)],[36,33,28,22],p,3.6,(-9,0),2.1,'b3152f')
        q=curve([(-36,120),(-46,60),(-46,8),(-22,-16),(20,-16),(46,8),(44,60),(36,120)]); fill(q,p['skin'])
        with within(q):
            path([(8,140),(20,40),(14,-30),(80,-30),(80,140)],p['sh'])
            for X in(-20,0,20): stroke([(X,0),(X*.7,50,X*.4,90)],alpha(p['deep'],.4),3.4)
        stroke([(-36,120),(-46,60),(-47,8)],p['line'],3.8); stroke([(47,8),(44,60),(36,120)],p['line'],3.8)

def office():
    rect(-B,-B,W+2*B,H+2*B,grad(0,-B,0,700,'14060f','3a1220','1b0812'))
    for i in range(-1,8):
        for j in range(-1,10):
            x,y=i*84-24,j*66-34; r=random.Random(i*31+j); c=r.choice(('4b1a24','42151f','55212a'))
            rect(x+2,y+2,80,62,grad(x,y,x,y+62,c,'240b14'),3,'12040b',2.6); rect(x+8,y+8,68,50,None,2,alpha('8a4038',.4),1.6)
            rect(x+27,y+16,30,14,'d3b88c',1,'1a0a0c',1.6); line(x+31,y+21,x+31+r.uniform(10,22),y+21,'6b4a3a',1.6); line(x+31,y+25,x+31+r.uniform(8,20),y+25,'6b4a3a',1.4)
            stroke([(x+33,y+38),(x+42,y+48,x+51,y+38)],'e0a954',3.4)
    rect(-B,-B,W+2*B,H+2*B,radial(300,420,470,alpha('ff9a4a',.34),alpha('8a2a20',.12),alpha('0a0208',.72)))
    rect(-B,-B,W+2*B,260,grad(0,-B,0,190,'070208',alpha('070208',0)))

def lamp(x,y,s=1,a=1):
    with at(x,y,s):
        rect(-5,-10,10,130,grad(-5,0,5,0,'6b431c','f2c878','6b431c')); oval(0,122,48,11,'8a5a26','16070f',3)
        q=poly([(-74,0),(-62,-44,0,-46),(62,-44,74,0)]); fill(q,grad(0,-46,0,0,'0f5a44','2fae7c')); ring(q,'06170f',4); stroke([(-52,-18),(-40,-34,-6,-37)],'b6ffdc',4); path([(-70,1),(70,1),(58,9),(-58,9)],HOT)
        bloom(0,18,210,'ffb45a',.55*a); bloom(0,8,96,'fff0c0',.5*a)
        beam([(-64,6),(64,6),(150,124),(-150,124)],6,0,6,0,124,alpha('ffd48a',.34*a),alpha('ffb45a',0))

def desk(y=560):
    path([(-B,y+34),(40,y),(500,y),(W+B,y+34),(W+B,H+B),(-B,H+B)],grad(0,y,0,H,'8a4324','4a1d18','14060a'),'14060a',4)
    line(40,y+1,500,y+1,alpha('ffcf8a',.85),3)
    for i in range(12): yy=y+14+i*i*3.2; stroke([(-B,yy+8),(270,yy-4+sin(i)*7,W+B,yy+10)],alpha('1c0809',.35),2.2)

# ---------------------------------------------------------------- the shots

def flare(x,y,c=AMB,a=.5,w=300):
    p=grad(x-w,y,x+w,y,alpha(c,0),alpha(c,a),alpha('ffffff',a),alpha(c,a),alpha(c,0)); p.setBlendMode(PLUS); oval(x,y,w,2.6,p)

def shot0(u,t,m):
    g=mix(20,132,ease(u*1.25))
    with cam(mix(1,1.13,smooth(u)),270,430):
        plate('lobby',lobby); f=flick(t)
        ink.C.save(); ink.C.clipRect(sk.Rect.MakeXYWH(130,230,280,434),True); car(130,230,280,434,f); door(130-g,230,140,434,-1); door(270+g,230,140,434,1); ink.C.restore()
        rect(130,230,280,434,None,0,'e2b468',3)
        dial(270,214,64,0,blank=True,t=t)
        for e in(-1,1):
            x=270+e*222; bloom(x,330,150,'ffa548',.42); path([(x-15,300),(x+15,300),(x+9,352),(x-9,352)],HOT,'6f4d22',2.6); line(x-20,298,x+20,298,'d8a95c',5); line(x-13,354,x+13,354,'d8a95c',5)
            beam([(x-13,300),(x+13,300),(x+60,130),(x-60,130)],10,x,300,x,130,alpha('ffb45a',.4),alpha('ffb45a',0))
        bloom(270,440,330,'7fe0bd',.3*f*(g/132))
        beam([(270-g,664),(270+g,664),(270+g*2.7,980),(270-g*2.7,980)],5,0,664,0,960,alpha('b8f5d6',.62*f),alpha('5fbf9d',.05))
        for e in(-1,1): beam([(270+e*g,235),(270+e*g,660),(270+e*(g+150),900),(270+e*(g+60),235)],22,270+e*g,0,270+e*(g+150),0,alpha('8fe8c8',.16*f),alpha('8fe8c8',0))
        z=mix(1.1,.93,u); y=mix(858,796,u); st=t*6.4
        path([(270-30*z,y-6),(270+30*z,y-6),(270+124,1010),(270-124,1010)],soft('02050ccc',7))
        backview(270+sin(st)*3,y,z,st,sin(st)*.8,'c9ffe4')
    dust(t,'d8ffe9',34,2,(120,200,300,520))
    finish(t)

def shot1(u,t,m):
    dy=mix(-64,40,smooth(u))
    with cam(1.12,270,400,mix(16,-12,u),0,mix(-3.2,-1.4,u)):
        def panel():
            metal(5); rect(70,-B,400,H+2*B,soft('000000bb',14)); brushed(76,-B,388,H+2*B,'2a221d','5c4835','856543',9)
            line(77,-B,77,H+B,alpha('ffe2a8',.8),2.6); line(463,-B,463,H+B,'090605',4); line(92,-B,92,H+B,alpha('120b08',.7),2.4); line(448,-B,448,H+B,alpha('ffe2a8',.28),2)
        plate('panel',panel)
        ink.C.translate(0,dy)
        rect(176,112,188,58,'120d0c',4,'c79a56',2.6); text('AGE',272,158,48,'000000','tall'); text('AGE',270,156,48,'f1cf93','tall')
        for a in(110,430): screw(a,140,a)
        labels=(('78','70'),('62','54'),('46','38'),('30','22'),('14','6'))
        for j,row in enumerate(labels):
            for i,k in enumerate(row): disc_button(184+i*172,252+j*138,54,k)
        x=mix(30,560,smooth(u)); ink.C.translate(0,-dy)
        beam([(x-90,-B),(x-10,-B),(x-130,H+B),(x-250,H+B)],24,x-200,0,x,0,alpha('9fe0c4',0),alpha('c8ffe6',.3),alpha('9fe0c4',0))
        beam([(x+20,-B),(x+34,-B),(x-86,H+B),(x-104,H+B)],3,x-100,0,x+30,0,alpha('ffffff',.1),alpha('ffffff',.26),alpha('ffffff',.1))
    # his shadow leans over the panel
    with at(mix(620,500,smooth(u)),620,1.5): fill(curve([(-92,-60),(-104,-150),(-60,-228),(30,-236),(92,-160),(80,-60),(190,20),(260,400),(-260,400),(-170,10)]),soft('020508c0',16))
    dust(t,'ffe3b5',18,5); finish(t,a=1)

def shot2(u,t,m):
    f=flick(t,1.4); q=smooth(u); bl=clip(1-abs(u-.62)*22)
    look=mix(-.7,.75,smooth(ago(u,.24,.36))) if u<.66 else mix(.75,0,smooth(ago(u,.66,.74)))
    sw=max(0,sin(ago(u,.7,.9)*pi))
    with cam(mix(1,1.1,q),270,360,sin(t*1.3)*3,0,mix(-1.2,1,q)):
        with cam(1.05,270,360,mix(14,-14,q)): plate('liftwall',wallplate,5)
        rect(0,-B,540,150,grad(0,-60,0,90,alpha('d9ffe9',.55*f),alpha('9fe0c4',0))); bloom(120,40,420,'8fe0c0',.34*f)
        b=sin(t*3.2); torso(270,350+b*1.5,1.14,breath=b,swallow=sw)
        with at(270,350): bloom(-150,-40,190,'ffd596',.12)
        face(270+look*4,348+b*2-sw*3,1.14,look*1.4,turn=look*.55,gaze=(look,.05),lid=bl,worry=1,wide=1.08,sweat=1,gape=.12+.1*sin(t*9) if .3<u<.6 else 0,t=t)
    rect(0,0,W,H,alpha('02080a',.35*(1-f)))
    dust(t,'d8ffe9',22,7); finish(t)

def shot3(u,t,m):
    on=0 if u<.16 else (.7 if int(u*60)%2 else .15) if u<.26 else 1
    z=mix(.92,1.62,ease(ago(u,.18,1))) if u>.18 else .92
    with cam(z,270,380,sin(t*40)*1.4*(on>0)*(1-u),0,mix(2,0,u)):
        board(270,380,184,62); rect(-B-60,-B,W+2*B+120,H+2*B,alpha('030507',.6-.25*on))
        line(124,-B-40,124,H+B,'090605',5); line(127,-B-40,127,H+B,alpha('ffe2a8',.35+.3*on),2)
        if on:
            for i in range(14):
                g=i*pi/7+t*.12; w=.05+.03*sin(i*3+t*2); beam([(270+cos(g-w)*80,380+sin(g-w)*80),(270+cos(g+w)*80,380+sin(g+w)*80),(270+cos(g+w)*470,380+sin(g+w)*470),(270+cos(g-w)*470,380+sin(g-w)*470)],7,270+cos(g)*80,380+sin(g)*80,270+cos(g)*400,380+sin(g)*400,alpha('ffa63a',.3*on),alpha('ffa63a',0))
        disc_button(270,380,84,'30',on)
        if on: bloom(270,380,430,'ff8a20',.42*on+.06*sin(t*11)); flare(270,380,'ffc46a',.5*on,330)
    dust(t,'ffd58f',34,9); finish(t,a=1)

def shot4(u,t,m):
    pan=mix(0,330,smooth(ago(u,.02,.62)))
    lx,ly=mix(180,300,smooth(ago(u,.2,.8)))+sin(t*2)*12,mix(520,330,smooth(ago(u,.05,.5)))+cos(t*2.6)*9
    with cam(1.06,270,400,sin(t*2.3)*3,0,1.6):
        plate('metal',metal)
        ink.C.save(); ink.C.translate(0,pan)
        disc_button(270,430,74,'30',.9+.1*sin(t*13))
        for i,(x,d) in enumerate(((96,0),(130,12),(164,4),(198,18))):
            stroke([(x,196+d),(x+22,250,x+8,332-d)],'050304',8); stroke([(x-1,196+d),(x+21,250,x+7,332-d)],alpha('ffe6bd',.8),2.6)
        scratch("DON'T",262,-112,112,ago(u,.05,.6),3); scratch('LET',300,42,104,ago(u,.55,.95),7)
        ink.C.restore()
        d=sk.Paint(Shader=sk.GradientShader.MakeRadial((lx,ly),330,[col('00000000'),col('02030612'),col('020306d8'),col('020306f6')],[0,.42,.86,1])); rect(-B,-B,W+2*B,H+2*B,d)
        bloom(lx,ly,250,'bfe8d8',.24); bloom(270,430+pan,290,'ff8a20',.4)
        r=random.Random(2)
        for i in range(24):
            q=(t*.7+r.random())%1; x=r.uniform(120,410)+q*r.uniform(-26,26); y=300+q*q*330; line(x,y,x+3,y+r.uniform(3,9),alpha('ffe3ae',(1-q)*.9),1.8)
    finish(t,a=1)

def shot5(u,t,m):
    k=smooth(u); sh=1.6*(u>.7)*sin(t*70)
    with cam(mix(1.0,1.16,k),270,360,sh,0,mix(-1.6,-.2,u)):
        plate('metal',metal)
        d=mix(mix(320,236,smooth(u/.8)),96,smooth(ago(u,.8,1)))
        rect(-B,-B,W+2*B,H+2*B,'020306b8')
        beam([(270-d,-B),(270+d,-B),(270+d*.86,H+B),(270-d*.86,H+B)],14,270-d,0,270+d,0,alpha('ffb765',.1),alpha('c89060',.42),alpha('ffb765',.1))
        q=clip((d-20)/200)
        for i,(a,b,c,h) in enumerate((("DON'T",262,150,104),('LET THE',262,276,79),('DOORS',262,376,94),('CLOSE',262,492,106))):
            scratch(a,b,c,h,1,i*3+2,mix(.42,1,q) if i<3 else 1)
        for x,s in((84,0),(196,.3),(438,.6)):
            L=26+38*ease(u*1.3-s*.4); stroke([(x,616),(x+3,616+L*.5,x-1,616+L)],'050304',4)
        bloom(270,570,300,'ff3a1c',.34*k)
        for e in(-1,1):
            x=270+e*d; path([(x,-B),(270+e*430,-B),(270+e*430,H+B),(270+e*d*.86,H+B)],soft('010204b8',10)); line(x,-B,270+e*d*.86,H+B,alpha('ffd596',.42),2.4)
    dust(t,'ffd58f',16,3); finish(t,a=1)

def shot6(u,t,m):
    hit=ease(ago(u,.1,.34)); sq=ago(u,.42,1); g=mix(168,71,smooth(ago(u,0,.42))); jolt=max(0,1-abs(u-.45)*9)
    g+=2.5*sin(t*34)*(sq>0)*(1-sq*.4)
    with cam(mix(1.02,1.14,u),270,380,jolt*7*sin(t*90),jolt*5,mix(2.5,-1,u)):
        rect(-B,-B,W+2*B,H+2*B,'06090f'); ink.C.save(); ink.C.clipRect(sk.Rect.MakeLTRB(270-g,-B,270+g,H+B),True)
        rect(-B,-B,W+2*B,H+2*B,grad(0,0,0,H,'ffd38a','ffedbf','d9893e')); 
        for i in range(5): line(270+(i-2)*60,-B,270+(i-2)*34,560,alpha('9a5a26',.5),5)
        path([(150,560),(390,560),(520,1030),(20,1030)],'8f4e22'); bloom(270,300,320,'ffffff',.6); ink.C.restore()
        for e in(-1,1):
            x=270+e*g; o=x if e>0 else x-460
            brushed(o,-B,460,H+2*B,'121b22','26343a','3d4f50',21+e,True)
            rect(o,-B,460,H+2*B,grad(x,0,x+e*330,0,alpha('000000',0),alpha('02050a',.78)))
            for k in range(3): line(x+e*(64+k*13),-B,x+e*(64+k*13),H+B,alpha('8fb0a6',.32),1.8)
            path([(x,-B),(x+e*30,-B),(x+e*30,H+B),(x,H+B)],grad(x,0,x+e*30,0,'1a1513','050507')); line(x+e*2,-B,x+e*2,H+B,'ffe2a0',4.6); line(x+e*30,-B,x+e*30,H+B,alpha('9fc0b4',.6),2)
        bloom(270,360,g*3.2,'ffb75c',.42)
        X,Y=mix(150,272,hit),mix(900,500,hit)
        p=dict(LIFT,rim='ffe7ae')
        path([(X-50,Y-250),(X+90,Y-250),(X+150,Y+150),(X-40,Y+240)],soft('02040a99',20))
        grabbing(X,Y,1.12,mix(-22,1,hit)+sin(t*30)*(sq>0),p,shake=sin(t*41)*(sq>0),fan=mix(1,.74,ago(u,.3,.45)))
        if .42<u<.7:
            q=ago(u,.42,.7); r=random.Random(4)
            for i in range(20):
                a=r.uniform(-pi,0); v=r.uniform(60,230)*ease(q); e=1 if i%2 else -1; x=270+e*g+cos(a)*v; y=310+sin(a)*v+190*q*q; line(x,y,x-cos(a)*13,y-sin(a)*13-6*q,alpha('ffe9a8',1-q),2.6)
    finish(t)

def mirrorframe():
    wallplate()
    rect(28,84,424,560,soft('000000cc',18)); rect(34,88,412,548,grad(34,88,446,636,'e8c27a','6c4a24','c79a56','392513'),14,'120b08',4); rect(50,104,380,516,'0b0806',8); rect(56,110,368,504,grad(56,110,424,614,'0f3a38','1d5a50','0b2829'),5)
    for x,y in((42,96),(438,96),(42,628),(438,628)): dot(x,y,15,'d8a95c','120b08',3); dot(x,y,6,'6c4a24')
    for i in range(12): dot(80+i*29,96,4,'f7dfa4','3a2612',1.4); dot(80+i*29,628,4,'c79a56','3a2612',1.4)

def shot7(u,t,m):
    k=smooth(u); reach=ease(ago(u,.02,.35)); f=flick(t,2)
    with cam(mix(1.0,1.12,k),215,350,mix(0,12,k)):
        plate('mirror',mirrorframe)
        ink.C.save(); ink.C.clipRect(sk.Rect.MakeXYWH(56,110,368,504),True)
        for i in range(4): rect(72+i*92,120,78,300,None,3,alpha('9fe0c4',.2),2)
        line(50,440,430,440,alpha('c8ffe6',.4),6); bloom(236,130,280,'9fffd6',.42*f)
        torso(222,300,.78,GSUIT,GLASS,shade=1); face(222,300,.78,mix(0,3.5,smooth(ago(u,.5,1))),GLASS,gaze=(.12,.1),lid=0,wide=1.04,pupil=.8,smile=.15*k,t=t)
        beam([(90,110),(170,110),(20,614),(-60,614)],6,0,110,0,614,alpha('d8fff0',.2),alpha('d8fff0',.06)); beam([(200,110),(216,110),(66,614),(50,614)],2,0,110,0,614,alpha('d8fff0',.24),alpha('d8fff0',.05))
        rect(56,110,368,504,None,5,alpha('000000',.6),12); ink.C.restore()
        # door gap at the right
        g=mix(74,40,k); rect(470,-B,180,H+2*B,'05080d'); rect(470,-B,g,H+2*B,grad(470,0,470+g,0,'ffcf80','fff3cf')); rect(470+g,-B,200,H+2*B,grad(470+g,0,560,0,'3c4c4e','0c1318')); line(470+g,-B,470+g,H+B,HOT,4); bloom(500,390,240,'ffb75c',.5)
        # foreground, seen from behind, straining toward the gap
        sway=sin(t*21)*2*reach; bx=mix(262,292,reach)
        backview(bx,1290+sway*.4,1.9,0,3*reach,'ffd596',False,right=False)
        sx,sy=bx+110,664; hx,hy=mix(430,500,reach),mix(760,470,reach)+sway
        with at(hx,hy,.74,mix(-10,12,reach)): grabbing(0,0,1,0,dict(LIFT,rim='ffe7ae'),curl=reach,fan=.8)
        cel(limb([(sx-14,sy),(mix(sx+20,sx+58,reach),mix(760,630,reach)),(hx-4,hy+74)],[92,82,66]),'1c2443',('0f1429',16,10),(alpha('ffd596',.9),-5,3),edge='05060e',lw=4.4)
    dust(t,'c8ffe6',16,6); finish(t)

def shot8(u,t,m):
    g=smooth(ago(u,.12,.82)); k=ease(u)
    with cam(mix(1,1.3,smooth(u)),270,400,sin(t*47)*1.1*g,0,mix(0,-4,g)):
        plate('glass',lambda:(rect(-B,-B,W+2*B,H+2*B,radial(270,340,560,'2d7568','123c3a','031012')),[rect(-60+i*140,20,120,460,None,4,alpha('9fe0c4',.16),3) for i in range(5)],line(-B,560,W+B,560,alpha('c8ffe6',.25),9)),4)
        bloom(110,130,360,'9fffd6',.34*flick(t,3))
        torso(270,356,1.18,GSUIT,GLASS)
        face(270,356,1.18,0,GLASS,gaze=(0,mix(.1,-.5,g)),wide=mix(1,1.16,g),pupil=mix(1,.42,g),grin=mix(.02,1.42,g),worry=mix(0,-1.05,g),t=t)
        oval(270,250,210,92,soft(alpha('010a0b',.62*g),30))
        for e in(-1,1): bloom(270+e*52,358,64,'d8fff0',.42*g)
        # fogged breath and hairline cracks grow in the mirror
        oval(270,520,150*g+20,52,soft(alpha('d8fff0',.1+.05*sin(t*3)),24))
        r=random.Random(12)
        for i in range(9):
            a=i*.7+r.uniform(-.2,.2); X,Y=500,150; pts=[(X,Y)]
            for j in range(5): a+=r.uniform(-.32,.32); X+=cos(a)*46*g; Y+=sin(a)*46*g; pts.append((X,Y))
            stroke(pts,alpha('031012',.7),4); stroke(pts,alpha('e6fff5',.8),1.5)
    beam([(20,0),(110,0),(-60,960),(-150,960)],5,0,0,0,960,alpha('d8fff0',.16),alpha('d8fff0',.03)); beam([(420,0),(520,0),(330,960),(230,960)],9,0,0,0,960,alpha('d8fff0',.13),alpha('d8fff0',.02))
    finish(t,'010807',1)

def shot9(u,t,m):
    pr=smooth(ago(u,.22,.44)); hit=ago(u,.44,.62); lit=mix(.75,1,pr); boom=max(0,1-hit) if u>.44 else 0
    with cam(mix(1.02,1.2,smooth(u)),230,380,boom*6*sin(t*88),boom*4,mix(-3,2,u)):
        board(210,360,206,72); rect(-B,-B,W+2*B,H+2*B,'03060a78')
        line(52,-B,52,H+B,'090605',5); line(55,-B,55,H+B,alpha('ffe2a8',.6),2)
        disc_button(210,360,88,'30',lit,pr)
        x,y=mix(420,236,pr),mix(560,384,pr)
        bloom(210,360,320,'ff8a20',.36+.3*boom)
        path([(x-6,y+20),(x+70,y-6),(x+420,y+200),(x+400,y+520),(x+80,y+130)],soft('010203aa',18))
        pointing(x,y,1.05,36,dict(GLASS,rim='ffd596'),dict(GSUIT,rim='ffb765'))
        if u>.44:
            for i in range(3):
                q=clip(hit*1.4-i*.2); dot(210,360,100+q*330,None,alpha('ffc05a',(1-q)*.75*(q>0)),9*(1-q)+1)
            bloom(210,360,520,'ffcf80',.8*boom)
    if u>.62: rect(0,0,W,H,alpha('ff2a14',.12*(sin(t*20)>0)))
    dust(t,'ffd58f',20,4); finish(t,a=1)

def shot10(u,t,m):
    v=22+8*smooth(ago(u,.06,.9)); sp=.4+.6*sin(clip(u)*pi)
    jx,jy=sin(t*61)*3*sp,cos(t*73)*3*sp
    with cam(mix(1.02,1.1,u),270,380,jx,jy,sin(t*19)*.7*sp):
        rect(-B,-B,W+2*B,H+2*B,grad(0,0,0,H,'0b1820','102a2d','03070c'))
        for e in(-1,1):
            for i in range(5):
                x=270+e*(150+i*58); path([(x,-B),(x+e*50,-B),(x+e*(50+i*12),H+B),(x+e*i*10,H+B)],alpha('2c5a55',.38),'050c10',4)
        # floors racing past the seams
        for i in range(10):
            y=((i*140+t*1900)%1400)-220
            for e in(-1,1):
                x=270+e*214; beam([(x-13,y),(x+13,y),(x+13,y+150),(x-13,y+150)],5,x,y,x,y+150,alpha('ffb24a',0),alpha('ffe0a0',.95),alpha('ffb24a',0))
                beam([(x,y),(x,y+150),(270+e*70,y+260),(270+e*70,y+70)],16,x,0,270+e*70,0,alpha('ffb24a',.2),alpha('ffb24a',0))
        r=random.Random(8)
        for i in range(34):
            x=r.uniform(0,540); L=r.uniform(60,240)*sp; y=((r.random()*1300+t*r.uniform(1300,2300))%1300)-200; line(x,y,x,y+L,alpha('bff5de',.1+.14*r.random()),r.uniform(1,2.6))
        pulse=.5+.5*sin(t*24); bloom(270,420,300,AMB,.16+.14*pulse)
        torso(270,528,.66); face(270,524+sin(t*50)*1.5,.66,sin(t*23)*2.4,turn=sin(t*5)*.2,gaze=(0,-1),worry=1,wide=1.32,gape=.75+.2*sin(t*17),sweat=1,pupil=.7,t=t)
        rect(98,154,344,196,'0a0a0d',16); rect(98,154,344,196,None,16,'b98a48',4); rect(107,163,326,178,None,11,alpha('ffdc9a',.35),1.8)
        dial(270,334,152,v,t=t)
        rect(222,262,96,76,'0c0504',8,'e3b566',3); text(int(v+.5),270,328,76,'ff6a2a','tall'); 
        ink.C.save(); ink.C.clipRect(sk.Rect.MakeXYWH(222,262,96,76),True); bloom(270,300,84,'ff5a1e',.42); ink.C.restore()
        for a in(118,422): screw(a,174,t*(3 if a<200 else -4),6)
    rect(0,0,W,H,alpha('ffe0a0',.1*pulse*sp)); finish(t,a=1)

def shot11(u,t,m):
    g=mix(12,232,ease(ago(u,0,.42))); pop=clip((u-.66)*9); down=smooth(ago(u,.3,.44))*(1-smooth(ago(u,.72,.82)))
    b=sin(t*4)*(1-pop)+pop*1.4
    with cam(mix(1.0,1.1,smooth(u)),270,350,0,mix(0,-6,u)):
        plate('liftwall',wallplate,5); bloom(270,70,430,'9fffd6',.34*flick(t))
        torso(270,280,.7,SUIT,HALL,tight=1,pop=pop,breath=b)
        face(270,280+down*10+b,.7,sin(t*3)*.8,HALL,turn=mix(0,.1,down),gaze=(0,mix(0,1,down)),lid=.22*down,worry=1,wide=mix(1.02,1.28,pop),gape=.06 if u<.66 else .75,age=1,t=t)
        if pop:
            q=ago(u,.66,.98); X,Y=286+130*q,581-210*q+330*q*q; line(X-12,Y+8,X-34,Y+26,alpha(HOT,.6*(1-q)),3); dot(X,Y,9+15*q,'10142a','d7e2ee',3); dot(X-3,Y,2.4,'d7e2ee'); dot(X+4,Y,2.4,'d7e2ee')
            for i in range(7): a=i*pi/3.5; d=ease(q*2)*56; line(280+cos(a)*(d+8),581+sin(a)*(d+8),280+cos(a)*(d+20),581+sin(a)*(d+20),alpha(HOT,1-clip(q*2)),3)
        for e in(-1,1):
            x=270+e*g
            ink.C.save(); ink.C.translate(0,-B-40); door(x if e>0 else x-330,0,330,1140,e); ink.C.restore()
            bloom(x,330,130,'9fffd6',.26)
        warm=ease(u*1.6); bloom(40,560,420,'ff9a45',.2*warm)
    dust(t,'d8ffe9',20,8); finish(t)

def shot12(u,t,m):
    buzz=sin(t*85)*2.2*(sin(t*7)>-.2); n=int(mix(37,2911,ease(u*1.15)))
    with cam(mix(1,1.1,smooth(u)),270,350,0,0,mix(-5,-2,u)):
        plate('carpet',lambda:(wallplate(('1b2438','0d1426','04060e'),'5f7396'),),9)
        bloom(270,380,440,'5b8cff',.34)
        p=dict(LIFT,skin='a98a92',sh='4c3f63',deep='2c2747',rim='cfe0ff')
        with at(buzz,0):
            sleeve([(410,760),(440,860),(470,1080)],[190,210,240],SUIT); cel(limb([(396,716),(408,768)],[150,160]),SUIT['shirt'],(SUIT['shirtsh'],-40,0),edge=SUIT['line'],lw=4)
            cel(curve([(200,560),(330,480),(470,470),(480,640),(450,740),(330,750),(230,690)]),p['skin'],(p['sh'],-40,-20),edge=p['line'],lw=4)
            rect(118,128,304,560,soft('000000cc',20),40); rect(114,120,312,572,grad(114,120,426,690,'6a7489','1a1f2c','414a5e'),42,'05070d',4); rect(122,128,296,556,'05060b',36)
            scr=sk.Path(); scr.addRoundRect(sk.Rect.MakeXYWH(129,135,282,542),30,30); fill(scr,grad(130,130,410,680,'1c2f6b','3a2a63','0d1330'))
            with within(scr):
                bloom(330,220,220,'7a9cff',.36); rect(222,146,96,22,'000000',11)
                text('Missed calls',270,206,23,'c9d6ff','regular'); text(f'{n:,}',270,280,76,'ffffff','bold')
                text('in 8 years',270,317,24,'ff7d6b','bold')
                roll=(u*7.5)%1; base=int(u*7.5); names=('Mom','Dad','Mom','Unknown','Mom','Grandma','Mom','Best friend')
                ink.C.save(); ink.C.clipRect(sk.Rect.MakeXYWH(129,334,282,343),True)
                for i in range(7):
                    y=274+i*68+roll*68; k=(i-base)%8; a=clip((y-300)/40)
                    rect(141,y,258,60,alpha('dfe8ff',.16*a),15); dot(169,y+30,17,alpha('ff4b45',a))
                    with at(169,y+30,.8,135): stroke([(-10,-3),(-7,5,0,5),(7,5,10,-3)],alpha('ffffff',a),5.4)
                    text(names[k],196,y+27,19,alpha('ffffff',a),'bold','left'); text(f'{8-(i-base)//2%8} years ago',196,y+47,14.5,alpha('c3cff2',a),'regular','left')
                ink.C.restore()
                path([(129,135),(236,135),(129,420)],alpha('ffffff',.07))
            for i,(y,L) in enumerate(((452,64),(512,70),(572,66),(630,54))): finger([(462,y+34),(440,y+8),(424-L*.4,y+2)],[52,46,34],p,4,(0,-12),nail=.8)
            finger([(196,712),(120,650),(112,560),(128,500+sin(t*4)*4)],[74,62,50,38],p,4,(-14,0),nail=1)
        bloom(270,400,380,'86a8ff',.2+.08*sin(t*30))
    dust(t,'cfe0ff',16,11); finish(t)

def shot13(u,t,m):
    up=smooth(ago(u,.34,.58)); gl=smooth(ago(u,.56,.68))
    with cam(mix(1.0,1.2,smooth(u)),256,360):
        with cam(1.03,270,300,mix(-8,8,u)): plate('office',office,1.6)
        # swinging pendulum clock with no hands
        rect(404,150,84,230,'1c0810',10,'c18a45',3); dot(446,196,31,'f0dcb4','2a0f12',4); [line(446+cos(i*pi/6)*22,196+sin(i*pi/6)*22,446+cos(i*pi/6)*27,196+sin(i*pi/6)*27,'2a0f12',2.4) for i in range(12)]
        q=sin(t*3.1)*.32; line(446,240,446+sin(q)*108,240+cos(q)*108,'e0a954',3.6); dot(446+sin(q)*108,240+cos(q)*108,14,'e0a954','2a0f12',3)
        bloom(130,470,330,'ff9a45',.3)
        recruiter(262,350,.72,mix(-2,5,up),bow=1-up,smile=.2+.5*gl,glint=gl,t=t)
        desk(566)
        lamp(98,470,.86,flick(t,5)*1)
        with at(270,0):
            path([(-96,584),(70,580),(92,632),(-112,638)],'ead9bd','1c0809',3); [line(-84,594+i*10,60-(i%2)*26,592+i*10,'8a6a58',2.4) for i in range(4)]
            a=(1-up)*sin(t*9)*6; cel(limb([(112,470),(176,540),(196,618)],[62,72,64]),'3a0f22',('200713',-18,0),('ff9f62',3,4),edge=ROOM['line'],lw=3.4); nails(-6+a,616,.46,-91)
            pen=(-74+a,622); line(*pen,pen[0]+44,pen[1]-66,'0c0509',7); line(pen[0]+3,pen[1]-5,pen[0]+44,pen[1]-66,'e0a954',2)
    dust(t,'ffd9a0',30,13); finish(t,'0a0206')

def resume(w=300,h=430,red=0):
    rect(8,12,w,h,soft('0a0206bb',12)); rect(0,0,w,h,grad(0,0,w,h,'fff6e2','ecd8b8'),3,'2a1210',2.4)
    text('RÉSUMÉ',24,54,42,'2a1210','tall','left'); line(24,66,w-24,66,'2a1210',3)
    dot(w-52,38,0.1,'2a1210'); r=random.Random(3)
    for i in range(3): line(24,84+i*12,24+r.uniform(120,230),84+i*12,'9a7c68',3.6)
    text('EXPERIENCE',24,146,23,'9c2430','tall','left')

def shot14(u,t,m):
    q=ease(ago(u,.06,.72)); 
    with cam(mix(1.04,1.14,u),270,400):
        def top():
            rect(-B,-B,W+2*B,H+2*B,grad(0,-B,0,H,'31100f','7a3a20','4a1d18'))
            r=random.Random(6)
            for i in range(60): y=-B+i*19; stroke([(-B,y),(150,y+r.uniform(-12,12),300,y+r.uniform(-8,8)),(440,y+r.uniform(-12,12),W+B,y)],alpha('1c0809',r.uniform(.12,.4)),r.uniform(1.4,4))
            for y in(210,640): line(-B,y,W+B,y,'1c0809',5); line(-B,y+3,W+B,y+3,alpha('ffb46a',.3),1.6)
        plate('top',top); bloom(250,350,420,'ffb45a',.5)
        # paper and hand share a perspective plane
        M=sk.Matrix(); M.setPolyToPoly([sk.Point(0,0),sk.Point(540,0),sk.Point(540,960),sk.Point(0,960)],[sk.Point(74,70),sk.Point(466,70),sk.Point(590,960),sk.Point(-50,960)])
        ink.C.save(); ink.C.concat(M); y=mix(-460,150,q); a=mix(-13,3.5,q)
        with at(104,y,1.16,a):
            for i in range(3): rect(12,-40-i*46*(1-q),276,30,soft(alpha('ffe6c0',.14*(1-q)),9))
            resume()
            for i in range(2):
                Y=166+i*150; rect(24,Y,40,40,'d3b494',3); line(76,Y+9,210-i*20,Y+9,'2a1210',5); [line(76,Y+22+k*12,250-k*30,Y+22+k*12,'9a7c68',3.4) for k in range(3)]
            rect(24,232,252,66,'2a121018',3); [line(28+i*17,296,42+i*17,234,'9c243055',2.4) for i in range(15)]
            line(24,372,240,372,'9a7c68',3.4); line(24,386,200,386,'9a7c68',3.4)
            with at(216,-84-150*smooth(ago(u,.8,1)),.94,180-a*.6): nails(0,0,1,0,1+.08*sin(t*6))
        ink.C.restore()
        beam([(120,-B),(360,-B),(560,700),(-40,700)],30,0,-B,0,700,alpha('ffd48a',.24),alpha('ffd48a',0))
    dust(t,'ffd9a0',22,14); finish(t,'0a0206',1)

def silhouettes(k):
    def f(e):
        rect(-40,-40,80,80,grad(0,-34,0,34,'ffdf9e','e0782e')); rect(-14,-24,28,60,'3a0f12'); line(0,-24,0,36,'ffdf9e',1.6)
        with at(1,34,.13*k): backview(0,0,1,0,0,'2a0a10',False)
        path([(-34,16),(6,-36),(17,-36),(-26,28)],'ffffff55')
    return f

def shot15(u,t,m):
    with cam(mix(1.02,1.16,smooth(u)),262,350,sin(t)*3):
        with cam(1.25,270,300,mix(-10,8,u)): plate('office5',office,6)
        bloom(80,470,380,'ff9a45',.42)
        recruiter(262,340,1.12,mix(-2,-7,smooth(u))+sin(t*1.7)*.5,mouthv=m,smile=.45,lens=silhouettes(1+.1*u),t=t)
        rise=ease(ago(u,.08,.36)); x,y=436,mix(900,520,rise)+sin(t*2.2)*3
        with at(x,y,.92,8):
            cel(limb([(6,150),(20,260),(60,520)],[100,130,180]),'3a0f22',('200713',-40,0),('ff9f62',5,0),edge=ROOM['line'],lw=4.4)
            finger([(4,60),(-4,-40),(-8,-100),(-8,-150)],[42,37,32,24],ROOM,4,(-10,0),2.2,'b3152f')
            cel(curve([(-44,40),(-30,10),(20,2),(56,20),(58,90),(42,160),(-28,160),(-46,100)]),ROOM['skin'],(ROOM['sh'],-30,0),(ROOM['rim'],5,0),edge=ROOM['line'],lw=4)
            for X in(54,29,4): finger([(X,92),(X,58),(X-1,24)],[29,31,29],ROOM,3.8,(-9,0)); stroke([(X-8,52),(X,47,X+8,52)],alpha(ROOM['deep'],.7),2.4)
            finger([(-36,120),(-22,92),(38,82)],[42,36,26],ROOM,4,(0,-9),1.7,'b3152f')
    dust(t,'ffd9a0',18,15); finish(t,'0a0206')

def shot16(u,t,m):
    k=smooth(u); gl=.55+.45*smooth(ago(u,.3,.6))
    with cam(mix(1.0,1.13,k),270,400,0,0,mix(1.4,-.8,u)):
        with cam(1.3,270,300,mix(8,-8,u)): plate('office5',office,6)
        recruiter(270,250-m*5,.98,sin(t*1.3)*1.2,mouthv=m,smile=.7,glint=gl,t=t)
        bloom(270,240,300,'ffb45a',.14)
        with at(80,318+sin(t*2)*2,1.0,mix(-1,.6,u)):
            w,h=380,720
            rect(8,-6,w,h,soft('0a0206cc',18)); rect(0,0,w,h,grad(0,0,w*.6,h,'fff4dc','ecd4ae','c99e78'),3,'2a1210',3)
            text('EXPERIENCE',28,42,34,'9c2430','tall','left'); line(28,53,w-28,53,'2a1210',3); rect(28,68,30,24,'c8a282',2); line(68,75,240,75,'2a1210',5); line(68,88,200,88,'9a7c68',3.4)
            hole=poly([(24,120),(60,113),(120,121),(190,112),(262,120),(318,113),(358,122),(352,170),(359,214),(300,222),(238,214),(170,223),(104,215),(58,222),(22,213),(29,168)])
            fill(hole,'030205')
            with within(hole):
                bloom(190,230,220,'ff4a1c',.24)
                for i in range(7): line(190+(i-3)*22,166,190+(i-3)*90,240,alpha('ff8a4a',.16),2)
                text('8 YEAR GAP',190,196,72,'ffb24a','tall'); bloom(190,170,190,'ff8a20',.3+.08*sin(t*14))
            ring(hole,'fff8ea',5); ring(hole,'2a1210',2)
            rect(28,244,30,24,'c8a282',2); line(68,251,260,251,'2a1210',5); [line(68,265+i*13,300-i*40,265+i*13,'9a7c68',3.4) for i in range(3)]; rect(28,330,30,24,'c8a282',2); line(68,337,220,337,'2a1210',5); [line(68,351+i*13,320-i*50,351+i*13,'9a7c68',3.4) for i in range(3)]
            q=ease(ago(u,.3,.72))*1.06; pts=[]
            for i in range(int(62*q)+1):
                a=-2.5+i/60*2*pi*1.03; pts.append((190+cos(a)*(190+i*.12),168+sin(a)*(76+i*.1)))
            if len(pts)>1: stroke(pts,'d01f2e',7); stroke([(a-1,b-2) for a,b in pts],alpha('ff8a80',.7),1.8)
        for e in(-1,1):
            x=270+e*192
            for i in range(4): finger([(x+e*52,452+i*34),(x+e*22,440+i*35),(x-e*18,444+i*34)],[34,31,22],ROOM,3.8,(0,-9),2,'b3152f')
    dust(t,'ffd9a0',18,16); finish(t,'0a0206',1)

def shot17(u,t,m):
    k=smooth(u); f=.55+.45*(sin(t*9)+sin(t*23)>-.5)
    with cam(mix(1.0,1.55,k*k),270,430,sin(t*.9)*3):
        plate('lobby',lobby); rect(-B,-B,W+2*B,H+2*B,'02040a66')
        car(130,230,280,434,1,True,t)
        for a in(0,.5):
            q=(t*.33+a)%1; y=230+q*434; beam([(150,y-40),(390,y-40),(390,y+40),(150,y+40)],14,0,y-40,0,y+40,alpha('8fb8d8',0),alpha('8fb8d8',.13),alpha('8fb8d8',0))
        bloom(270,664,190,'ff3a1c',.34*f,70)
        ink.C.save(); ink.C.clipRect(sk.Rect.MakeXYWH(130,230,280,434),True); g=126+3*sin(t*2); door(130-g,230,140,434,-1,.3); door(270+g,230,140,434,1,.3)
        q=ago(u,.42,.75); 
        for e in(-1,1): oval(270+e*15,404,6,4.4*smooth(q)*(0 if .86<u<.9 else 1),'ffd48a'); bloom(270+e*15,404,30,'ffb24a',.6*q)
        ink.C.restore(); rect(130,230,280,434,None,0,'8a6a3c',3)
        dial(270,214,64,0,blank=True,t=t*1.7,glowa=f*.8)
        for e in(-1,1):
            x=270+e*222; on=f if e<0 else .12; bloom(x,330,150,'ffa548',.36*on); path([(x-15,300),(x+15,300),(x+9,352),(x-9,352)],HOT if on>.5 else '6b5133','6f4d22',2.6); line(x-20,298,x+20,298,'d8a95c',5); line(x-13,354,x+13,354,'d8a95c',5)
        # what he dropped on the threshold
        beam([(60,640),(230,664),(330,900),(20,900)],18,60,0,330,0,alpha('ffa548',.16*f),alpha('ffa548',0))
        with at(196,716,1,-14,.55): rect(-44,-30,88,66,'3a1a1e',6,'05060e',3); rect(-44,-30,88,15,'52262a',6); stroke([(-14,-30),(-11,-45),(11,-45),(14,-30)],'05060e',6)
        for x,y,r,p in((322,700,18,0),(374,744,-24,1),(268,752,8,2)):
            w=sin(t*2.4+p)*4
            with at(x,y-abs(w),.9,r+w,.5): rect(-26,-34,52,68,'cfc6b4',1,'0a0c14',2); [line(-18,-22+i*10,14-(i%2)*8,-22+i*10,'6d6a72',2.4) for i in range(5)]
        q=(t*.4)%1; path([(230,560+q*30),(262,552+q*30),(268,584+q*30),(236,592+q*30)],alpha('cfc6b4',(1-q)*.8))
    rect(0,0,W,H,alpha('010206',ago(u,.8,1)*.75)); dust(t,'9fc4e0',22,17); finish(t,a=1)

SHOTS=(shot0,shot1,shot2,shot3,shot4,shot5,shot6,shot7,shot8,shot9,shot10,shot11,shot12,shot13,shot14,shot15,shot16,shot17)

def draw(n,u,t,mouth=0): SHOTS[n](clip(u),t,clip(mouth))
