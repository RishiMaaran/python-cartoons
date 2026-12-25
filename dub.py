"""Stereo mix, entirely synthesized here except for the Kokoro dialogue."""
import json
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf

sr=24000
pi=np.pi
rng=np.random.default_rng(88)
def time(d): return np.arange(round(sr*d))/sr
def window(t,a=.008,r=.025): return np.minimum(1,t/a)*np.clip((t[-1]-t)/r,0,1)
def pitch(key):return 440*2**((key-69)/12)
def osc(f,t):return np.sin(2*pi*f*t)
def glide(f,g,t):return osc(f+(g-f)*t/(2*t[-1]),t)
def noise(t,lo,hi):
    y=signal.sosfilt(signal.butter(2,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.standard_normal(len(t)))
    return y/(y.std()+1e-9)

def put(at,v,pan=0,echo=0):
    pos=round(at*sr); L=max(0,-pos); R=min(len(v),len(bus)-pos)
    if R<=L:return
    bus[pos+L:pos+R]+=np.asarray(v[L:R])[:,None]*np.sqrt([1-pan,1+pan])
    if echo:
        for dt,pan,g in ((.105,-.65,.31),(.175,.61,.27),(.29,-.54,.165),(.414,.5,.1),(.62,-.12,.05)):
            put(at+dt,v*echo*g,pan)

def hit(at,vol=.12,tail=.55,f=50):
    t=time(tail)
    put(at,vol*window(t,.001)*np.exp(-5*t/tail)*(osc(1,f*t+1.9*(1-np.exp(-43*t)))+.3*osc(2*f,t)+.4*np.exp(-t*55)*noise(t,700,3200)))

def chime(at,f,v=.05,d=1,pan=0):
    t=time(d);y=sum(osc(f*k,t)*np.exp(-t*(3+k)/d)/k for k in [1,2.01,2.92,4.19] if k*f<11000)
    put(at,v*y*window(t,.002),pan,.64)

def swish(at,d=.32,v=.032,lo=300,hi=4500,p=0):
    t=time(d);put(at,noise(t,lo,hi)*np.sin(pi*t/d)**2*v,p,.36)

def door(at,d):
    t=time(d);put(at,window(t,.13,.1)*(.016*noise(t,60,470)+.008*noise(t,1400,2150)+.02*glide(151,82,t)),.24,.5)
    hit(at+d-.06,.125,.38,62);hit(at+d+.058,.068,.18,133)

def lift():
    # Pressure builds under a four-note glass figure; hard drop to room tone for HR.
    for a,b,key in [(0,3,38),(3,6,34),(6,9,31),(9,11,37),(11,13,38),(13,15,34),(17,19,38),(19,20,31)]:
        t=time(T[b]-T[a]+.45)
        for i,(k,pan) in enumerate([(key,-.1),(key+12,.56),(key+19,-.56),(key+25,.4)]):
            f=pitch(k); amp=[.023,.015,.008,.004][i]
            put(T[a]-.25,window(t,.48,.61)*amp*(osc(f,t)+osc(f+.45,t)+.31*osc(f*2.002,t))*(.76+.22*osc(.4,t)),pan)
        for j,step in enumerate([36,31,37,24]):
            chime(T[a]+.18+j*.62,pitch(key+step),.015 if j!=0 else .023,2.65,(-1)**j*.53)
    t=time(T[20]);put(0,noise(t,85,340)*.004*window(t))
    for i in range(20):
        a=T[3]+i*.91-.005*i*i
        if a>T[11]:break
        hit(a,.038+i*.002,.31,59);hit(a+.196,.024,.17,69)
    chime(.03,792,.057,1.8);door(.25,1.29)
    swish(T[1]-.32,.42,.027,80,1400);hit(T[1]+.38,.16,1.4,42)
    chime(T[3]+1.54,588,.062,1.72)
    for j in range(5):swish(T[4]+.23+j*.24,.17,.014,3450,5100,-.4+j*.16)
    door(T[6]-.28,1.44); hit(T[7],.14,1.13,41)
    for j,f in enumerate([889,1187,1781]):
        t=time(2.27);put(T[7]+.27,(t/2.27)**3*osc(f+.42*j,t)*window(t)*.013,j*.42-.42)
    chime(T[9]+.62,791,.073,1.4);hit(T[9]+.62,.12,.29,91)
    t=time(T[11]-T[10]);put(T[10],window(t,.26,.15)*(.04*glide(42,156,t)+.022*noise(t,35,147)))
    for i in range(8):hit(T[10]+i*len(t)/sr/8,.062,.125,135+i*14)
    door(T[11]-.13,.82);chime(T[11],594,.06,1.5)
    for i in range(3):
        t=time(.27);put(T[12]+.2+i*.44,.05*window(t)*np.tanh(3*osc(149,t))*osc(21,t),-.22)
    swish(T[14]+.49,.59,.039,1050,4900,.24); hit(T[14]+1,.068,.21,132)
    for i in (15,16):
        a,b=round(sr*T[i]),round(sr*T[i+1]);put(T[i]+.055,voice[a:b]*.104,-.29,1.15)
    hit(T[16]+1.69,.145,1.17,40);swish(T[17]-.32,.38,.019)
    chime(T[18],792,.041);hit(T[18]+3.04,.11,.35,75);hit(T[19]+.48,.17,.43,94)
    swish(T[20]-.46,.41,.018,125,2400)

def clav(at,n,d,vol,pan=0,horn=False):
    t=time(d);f=pitch(n)
    phase=2*pi*f*t+.014*osc(5.5,t)+.6*(np.exp(-t*35)-1)
    if horn:
        w=np.tanh(1.15*np.sin(phase)+.57*np.sin(2*phase)+.29*np.sin(3*phase)+.11*np.sin(4*phase))
        amp=window(t,.037,.05)*(.6+.4*np.exp(-7*t))
    else:
        w=np.sin(phase+.8*np.exp(-8*t)*np.sin(phase*2))+.32*np.sin(phase*2)
        amp=window(t,.003,.037)*np.exp(-3*t/d)
    put(at,w*amp*vol,pan,.22)

def snare(at):
    t=time(.19);put(at,window(t,.001)*np.exp(-21*t)*(.027*noise(t,850,7300)+.037*osc(202,t)),.09)

def applause(at,d):
    for j in range(round(85*d)):
        dt=rng.random()*d;t=time(.083);v=.009*np.exp(-1.8*dt/d)
        put(at+dt,noise(t,550,rng.integers(2100,5100))*window(t,.001)*np.exp(-53*t)*v,rng.uniform(-.8,.8))

def quiz():
    # Short syncopated studio band vamps; leave space for the answer and punchline.
    beat=60/128
    for a,b in [(0,8),(13,16)]:
        for j,start in enumerate(np.arange(T[a],T[b]-.22,beat)):
            k=[38,43,40,45][(j//4)%4];major=(j//4)%4 in (1,3)
            if j%2:snare(start)
            else:hit(start,.095,.25,64)
            if j%4==3:hit(start+beat*.61,.065,.2,65)
            for m in [0,.56]:swish(start+beat*m,.063,.009,6400,10300,.28)
            clav(start,k+[0,12,7,10][j%4],.325,.055)
            for l in [12,16 if major else 15,22,26]:clav(start+.24,k+l,.178,.018,-.36,True)
    for a in [0,3,13]:
        for i,k in enumerate([62,66,69,76]):
            clav(T[a]+i*.132,k,.35 if i<3 else .57,.04,.24,True)
            chime(T[a]+i*.132,pitch(k+12),.023,.51,-.36)
        applause(T[a]+.17,1.46)
    for i in (5,7):
        chime(T[i]+.1,880,.049,.51);chime(T[i]+.19,1320,.043,.47)
    for j in range(3):
        hit(T[9]+.2+.52*j,.091,.25,106); chime(T[9]+.2+.52*j,pitch(66+j*2),.042,.31)
        a=T[10]+(T[11]-T[10])*j/3
        chime(a+.04,710,.052,.19); hit(a,.075,.47,56)
    for j in range(18):
        start=T[8]+.44*j;clav(start,[38,50,41,48][j%4],.48,.042);swish(start,.078,.011,4900,8300)
    hit(T[12]-.1,.155,.28,80)
    t=time(.63);put(T[12],window(t,.015,.082)*.065*np.tanh(3*(osc(103,t)+osc(146,t))))
    swish(T[15]+.5,.65,.027,600,4100,-.27)
    hit(T[19]+2.38,.135,.29,82)
    for i in range(2):
        t=time(.12);put(T[17]-.4+i*.16,window(t)*.026*(osc(697,t)+osc([1336,1477][i],t)))
    for i,k in enumerate([68,65,62,56]):clav(T[18]+1.38+i*.14,k,.31 if i<3 else .55,.053,-.06,True)
    applause(T[18]+1.62,.74)

if __name__=='__main__':
    for name,score in [('lift',lift),('quiz',quiz)]:
        cues=json.loads(Path(name+'.json').read_text());voice,rate=sf.read(name+'-vo.flac');assert sr==rate
        T={q['n']:q['t'] for q in cues};T[20]=len(voice)/sr
        bus=np.zeros((len(voice),2));score()
        speech=signal.sosfilt(signal.butter(2,72,'highpass',fs=sr,output='sos'),voice)
        speech=np.tanh(1.45*speech)*.81
        mix=np.tanh(bus+speech[:,None])*.97
        mix[-2400:]*=np.linspace(1,0,2400)[:,None]
        sf.write(name+'-mix.flac',mix,sr,subtype='PCM_24')
