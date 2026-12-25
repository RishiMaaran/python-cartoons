"""The elevator guy at night, in front of an eclipse. python avatar.py OUT.png [ice|void|gold]"""
import random
import sys
import ink
from ink import *
from ink import sk
from lift import PLUS, bloom, curve, face, fill, poly, ring, soft, torso, within

LOOKS={
 'ice':dict(sky=('2b4fb8','0f1b52','050716'),halo='8fb8ff',hot='f2f7ff',lens=('0a0f2a','2a56d8','9cc4ff'),
   p=dict(blush=False,skin='6d86cf',sh='26367a',deep='121a47',rim='e6f0ff',hair='0a0e20',hi='2f49a8',white='f3f7ff',iris='2b4fb8',lip='53639c',line='04050d'),
   s=dict(base='141d44',sh='0a0f28',deep='060919',rim='7fa8ff',line='04050d',shirt='dfe8ff',shirtsh='6f82bd',tie='4f86ff',tiesh='2445a8')),
 'void':dict(sky=('3a1650','170a2c','050309'),halo='e09df5',hot='fff2ff',lens=('1a0628','b53be0','ffc2f7'),
   p=dict(blush=False,skin='5b4285',sh='21153d',deep='0e0819',rim='f0b8ff',hair='08050f',hi='4a2b75',white='fbeeff',iris='8a3cc0',lip='5a3c78',line='030106'),
   s=dict(base='150d26',sh='0b0716',deep='06030c',rim='d98cff',line='030106',shirt='2a1c40',shirtsh='160d26',tie='d06cff',tiesh='6a2c94')),
 'gold':dict(sky=('a8331f','3a0f1c','0b0509'),halo='ffb45c',hot='fff4d6',lens=('1c0a08','ff6b2c','ffe08a'),
   p=dict(blush=False,skin='d99a72',sh='7a3a3a',deep='481f2a',rim='ffe0a0',hair='140b14',hi='6e2f3a',white='fff3dd',iris='5b3a26',lip='8d4a4c',line='0b0408'),
   s=dict(base='2a1420',sh='170a13',deep='0d060b',rim='ff9a5c',line='0b0408',shirt='f5e4cc',shirtsh='a3705c',tie='e8452c',tiesh='7a1f1c')),
}

def eclipse(x,y,r,k,turn=0):
    bloom(x,y,r*2.1,k['halo'],.62); bloom(x,y,r*1.35,k['halo'],.5)
    rng=random.Random(9)
    for i in range(130):
        a=i/130*2*pi+turn; g=r*rng.uniform(1.04,1.34)
        q=paint(alpha(k['halo'],rng.uniform(.05,.3)),rng.uniform(.8,2.6)); C2=ink.C
        C2.drawLine(x+cos(a)*r,y+sin(a)*r,x+cos(a+.05)*g,y+sin(a+.05)*g,q)
    dot(x,y,r+3,soft(k['hot'],7)); dot(x,y,r+3.4,k['hot']); dot(x,y,r,radial(x,y,r,'05060c','05060c','0a0d1c'))

def shades(k,t=0):
    """Drawn in face() units, over the eyes."""
    L=k['p']['line']
    for e in(-1,1):
        stroke([(e*84,-20),(e*110,-26)],L,15); stroke([(e*88,-24),(e*108,-29)],k['p']['rim'],2.6)
        lens=poly([(e*7,-22),(e*58,-34),(e*104,-33),(e*99,4),(e*84,30),(e*66,38,e*40,33),(e*20,28,e*12,6)])
        fill(lens,grad(0,-34,0,38,k['lens'][0],k['lens'][0],k['lens'][1],k['lens'][2]))
        with within(lens):
            # mountains and a low moon, as if he is looking at the same sky
            path([(e*52-60,60),(e*52-60,18),(e*52-38,2),(e*52-22,14),(e*52-4,-8),(e*52+16,12),(e*52+30,3),(e*52+60,22),(e*52+60,60)],alpha(L,.72))
            path([(e*52-34,-50),(e*52-14,-50),(e*52-42,60),(e*52-62,60)],alpha('ffffff',.34))
            path([(e*52-7,-50),(e*52-1,-50),(e*52-29,60),(e*52-35,60)],alpha('ffffff',.24))
        ring(lens,L,8.5); stroke([(e*10,-27),(e*58,-39),(e*105,-38)],k['p']['rim'],3)
    stroke([(-10,-15),(0,-20,10,-15)],L,10)
    stroke([(26,99),(37,96,42,84)],L,4.6); stroke([(43,78),(49,86,46,96)],alpha(k['p']['deep'],.9),3)

def avatar(name):
    k=LOOKS[name]; rect(0,0,512,512,radial(256,210,370,*k['sky']))
    rng=random.Random(3)
    for _ in range(80): dot(rng.uniform(0,512),rng.uniform(0,400),rng.uniform(.5,1.8),alpha('ffffff',rng.uniform(.2,.9)))
    eclipse(256,214,190,k)
    s=1.1; y=270
    torso(256,y,s,k['s'],k['p'])
    face(256,y,s,0,k['p'],smile=0,wide=.8)
    with at(256,y,s): shades(k)
    rect(0,400,512,112,grad(0,400,0,512,'00000000',k['sky'][2]+'cc'))

if __name__=='__main__':
    out,name=sys.argv[1],(sys.argv+['ice'])[2]
    S=sk.Surface(1024,1024); c=S.getCanvas(); c.scale(2,2); ink.bind(c); avatar(name)
    S.makeImageSnapshot().save(out,sk.kPNG)
