"""The reveals: a job posting on an animated case file, and on a game-show card."""
import random
from ink import *

def lines(x,y,size,step,c,*rows):
    for i,row in enumerate(rows): text(row,x,y+i*step,size,c,'regular','left')

def mark(x,y,w,h,p):
    if p>0:
        rect(x,y,w*ease(p),h,'ffca0070',2)
        line(x,y+h,x+w*ease(p),y+h-1,'fa6338',2)

def stamp(x,y,t,label='NOT ENTRY-LEVEL',size=1):
    if t<0:return
    v=clip(t/.12); s=size*(1+1.3*(1-v)**3-.11*sin(v*pi))
    with at(x,y,s,-7):
        c=alpha('ca2639',.96*v)
        rect(-171,-39,342,78,None,3,c,5); rect(-164,-32,328,64,None,1,c,1.5)
        text(label,0,24,64,c,'tall')
        if v==1:
            rng=random.Random(58)
            for _ in range(165):dot(rng.uniform(-171,171),rng.uniform(-39,39),rng.uniform(.25,1.3),'ffffffa2')

def case_file(n,u,t,local):
    z=local if n==18 else 4.83+local
    rect(-50,-50,660,1100,radial(205,472,628,'41545c','121e30','050813'))
    with at(260,456,1,7):
        rect(-269,-300,230,55,'aa744d',11);rect(-269,-272,530,700,grad(0,-320,0,470,'ac7955','503023'),9)
        text('HUMAN RESOURCES',-164,-277,15,'533227','mono');rect(-237,-243,470,660,'0909127c',4)
    with at(253,445,1,-6):
        rect(-224,-321,476,698,'cfccbf',2)
        for i in range(19):line(-192,-263+i*31,200,-263+i*31,'8d877980',1)
    fall=(1-ease(z/.28))*610
    j=(z-5.43)
    shake=9*exp(-21*j)*cos(90*j) if j>0 else 0
    with at(262,419+fall+shake,1+.046*smooth(z/4.4),-2.5+.29*z):
        rect(-226,-287,471,673,'00000060',7)
        rect(-230,-297,460,664,grad(-225,-297,205,334,'fcfaf1','fffdf9','e2ded7'),2)
        with at(-184,-290,1,-9):
            rect(-23,-18,46,34,'161820',4);rect(-21,-14,42,4,'444555',1)
            stroke([(-9,-6),(-13,-34),(-10,-49,0,-48),(11,-48,13,-34),(9,-6)],'a6abad',3)
        text('EXHIBIT  A',-198,-241,17,'772837','mono','left')
        text('SOME COMPANY, INC.',195,-241,16,'223449','mono','right');line(-199,-226,199,-226,'3c3b3e',2)
        lines(-190,-169,31,43,'3d6fbd','Junior Software and','Web Developer')
        mark(-192,-197,105,35,(z-.23)/.39)
        text('REQUIRED SKILLS',-196,-77,16,'424358','mono','left')
        lines(-190,-41,17.5,28,'2b2d33','2.');lines(-168,-41,17.5,28,'2b2d33','8+ years of software','development experience, with','deep knowledge of Java, C++','and Python')
        mark(-171,-60,77,25,(z-2.97)/.36)
        if z<5.31:
            line(-195,113,192,113,'86898c',1)
            text('JOB POSTING  /  0000000000',-194,146,15,'6d7684','mono','left')
        stamp(0,136,z-5.31, size=.94)
    glow(85+55*z,238,357,'ffcf98',.11)
    if n==19 and local>.92:
        with at(260,752,1):
            rect(-207,-26,414,54,'0c111c',3)
            text('ACTUALLY ENTRY-LEVEL',0,15,40,'ffe43d','tall')

def answer(u,t,local):
    rect(-50,-50,660,1110,radial(270,392,612,'de5061','9d2046','51152e'))
    with at(270,390,1,t*6):
        for i in range(16):
            with at(r=i*22.5):path([(0,0),(-70,-910),(70,-910)],'ffbc5830')
    with at(260,378+(1-ease(local/.18))*-710,1+.028*u,-2.5+3*u):
        rect(-219,-244,452,550,'380f32',19);rect(-224,-252,448,546,'ffb836',19,'371329',4)
        rect(-208,-236,416,515,'fffefa',10,'562147',3)
        for j in range(17):
            for y in [-244,286]:dot(-190+24*j,y,4.4,'fffccd' if (int(6*t)+j)%3 else 'ec791d')
        text('SOME COMPANY',0,-189,31,'402341');line(-184,-172,184,-172,'23213d',2)
        lines(-177,-128,29,38,'1b1b22','Mechanical Engineer,','New Grad'); mark(-181,-114,147,32,local/.25)
        lines(-177,-45,17.2,24,'2b2d33','The base salary for this role is','$280,000 per year.');lines(84,-45,17.2,24,'2b2d33','$182,000 to');mark(82,-61,82,22,local/.32)
        line(-184,6,184,6,'23213d',2);text('THE FINE PRINT',0,38,18,'b92146')
        dot(-175,75,2.4,'2b2d33');lines(-161,81,17.5,27,'2b2d33','Minimum 5+ years of professional','mechanical engineering experience','(internships do not count)');mark(-164,62,294,24,(local-.42)/.29)
        stamp(0,195,local-2.12,size=.89)
    text("ACTUALLY ENTRY-LEVEL",260,765,33,'fffade','tall',edge='371329',lw=4)
