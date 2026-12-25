"""python render.py lift|quiz [start_s end_s]  -> out/<film>.mp4 (1080x1920, 30fps)"""
import json,subprocess,sys
from math import sin,cos
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import soundfile as sf
import skia as sk
import ink

FPS=30
SCALE=2
S=None
STATE={}

def setup(film):
    global S
    import lift,quiz,proof
    STATE.update(film=film,art=lift if film=='lift' else quiz,proof=proof,cues=json.loads(Path(film+'.json').read_text()))
    S=sk.Surface(540*SCALE,960*SCALE)
    c=S.getCanvas();c.scale(SCALE,SCALE);ink.bind(c)
    rng=np.random.default_rng(5);g=rng.integers(0,255,(256,256),dtype=np.uint8)
    STATE['grain']=sk.Image.fromarray(np.dstack([g,g,g,np.full_like(g,255)]),colorType=sk.kRGBA_8888_ColorType)

def locate(t):
    cues=STATE['cues'];i=max(k for k,q in enumerate(cues) if q['t']<=t+1e-6)
    q=cues[i];end=cues[i+1]['t'] if i+1<len(cues) else q['end']
    return q,end

def caption(q,local):
    caps=q['caps']
    if local>q['spoken']-q['t']+.18:return
    k=max(i for i,c in enumerate(caps) if c[0]<=local+1e-6);age=local-caps[k][0]
    words=caps[k][1].split();size=47
    while sum(ink.font(size,'bold').measureText(w+' ') for w in words)>438 and size>29:size-=1
    f=ink.font(size,'bold')
    widths=[f.measureText(w+' ') for w in words];total=sum(widths)-f.measureText(' ')
    pop=1+.23*max(0,1-age/.12)**2;lift_=-8*max(0,1-age/.09)
    c=ink.C;c.save();c.translate(270,666+lift_);c.scale(pop,pop)
    x=-total/2
    for j,(w,wd) in enumerate(zip(words,widths)):
        yellow=j>=len(words)-(1 if len(words)>1 else 0)
        c.drawString(w,x,0,f,ink.paint('050507',12));c.drawString(w,x,0,f,ink.paint('050507e0',8.5))
        c.drawString(w,x,0,f,ink.paint('ffe43d' if yellow else 'ffffff'));x+=wd
    c.restore()

def frame(args):
    i,mouth=args
    if S is None:setup(sys.argv[1])
    t=i/FPS;q,end=locate(t);local=t-q['t'];u=local/max(.01,end-q['t']);n=q['n'];c=ink.C
    c.save();c.clear(sk.ColorBLACK)
    punch=max(0,1-local/.24)**2*.045;s=1.012+punch
    c.translate(270+1.3*sin(t*1.9)+.8*cos(t*4.7),480+1.1*cos(t*1.3))
    c.rotate(.25*sin(t*.7));c.scale(s,s);c.translate(-270,-480)
    film=STATE['film'];art=STATE['art'];proof=STATE['proof']
    if film=='lift' and n in(18,19):proof.case_file(n,u,t,local)
    elif film=='quiz' and n==19:proof.answer(u,t,local)
    else:art.draw(n,u,t,mouth)
    c.restore()
    caption(q,local)
    c.drawRect(sk.Rect.MakeWH(540,960),ink.radial(270,470,640,'00000000','00000000','000000'+('a0' if film=='lift' else '58')))
    p=sk.Paint(Shader=STATE['grain'].makeShader(sk.TileMode.kRepeat,sk.TileMode.kRepeat,sk.SamplingOptions(sk.FilterMode.kNearest),sk.Matrix.Translate(i*37%251,i*91%249)),
               BlendMode=sk.BlendMode.kOverlay,Alpha=18 if film=='lift' else 9)
    c.drawRect(sk.Rect.MakeWH(540,960),p)
    return np.asarray(S.makeImageSnapshot().toarray(colorType=sk.kBGRA_8888_ColorType)).tobytes()

def main():
    film=sys.argv[1];voice,sr=sf.read(film+'-vo.flac')
    cues=json.loads(Path(film+'.json').read_text())
    total=cues[-1]['end']+.35
    a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,total)
    frames=range(int(a*FPS),int(b*FPS))
    win=round(sr/FPS*1.5);env=np.sqrt(np.convolve(voice**2,np.ones(win)/win,'same'))
    mouth=[float(min(1,env[min(len(env)-1,round(i/FPS*sr))]*9.5)) for i in frames]
    Path('out').mkdir(exist_ok=True);out=f'out/{film}{"" if len(sys.argv)<4 else "-test"}.mp4'
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r',str(FPS),'-i','-',
         '-ss',str(a),'-t',str(b-a),'-i',film+'-mix.flac','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','17',
         '-pix_fmt','yuv420p','-profile:v','high','-movflags','+faststart','-c:a','aac','-b:a','192k','-ar','44100','-af','apad,afade=t=out:st=%.2f:d=0.25'%max(0,b-a-.25),'-shortest',out]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(9) as pool:
        for k,raw in enumerate(pool.imap(frame,zip(frames,mouth),chunksize=3)):
            proc.stdin.write(raw)
            if k%90==0:print(k,len(frames),flush=True)
    proc.stdin.close();proc.wait();print(out)

if __name__=='__main__':main()
