"""Perform the two shorts. A pipe separates caption groups, never speech takes."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf

SR=24000
# shot, character, performance speed, pause after line, phrasing
LIFT=[
 (0,'applicant',1.08,.11,"The elevator at|my job interview|didn't have|floor numbers."),
 (1,'applicant',.92,.36,"It had|ages."),
 (2,'applicant',1,.09,"I was|twenty two."),
 (3,'applicant',1,.31,"Only one button|lit up.|Thirty."),
 (4,'applicant',1.08,.05,"Above it,|somebody had|scratched a warning."),
 (5,'applicant',.94,.19,"Whatever you do,|don't let|the doors close."),
 (6,'applicant',1.13,.09,"I jammed|my hand|between them."),
 (7,'applicant',.97,.46,"My reflection|didn't."),
 (8,'applicant',.93,.22,"He just|smiled."),
 (9,'applicant',.99,.26,"And pressed|thirty."),
 (10,'applicant',1,.39,"The ride took|eight seconds."),
 (11,'applicant',1.05,.03,"When the doors|opened, my suit|was too tight."),
 (12,'applicant',1.04,.22,"My phone had|eight years|of missed calls."),
 (13,'applicant',1.08,.06,"A woman at|the desk|looked up."),
 (14,'applicant',1.07,.26,"She slid|my résumé|across the table."),
 (15,'recruiter',.98,.39,"Just one|question."),
 (16,'recruiter',.93,.73,"Can you explain|this eight year|gap?"),
 (17,'applicant',1.12,.12,"The elevator|was fiction.|This part isn't."),
 (18,'applicant',1.07,.16,"This junior|developer job|actually requires|eight years|of experience."),
 (19,'applicant',1.09,.68,"That's why|we built|Actually Entry|Level."),
]
QUIZ=[
 (0,'host',1.23,.06,"One hundred and|eighty two|thousand dollars!"),
 (1,'host',1.17,.07,"That's the bottom|of the salary|range for a|real new grad job."),
 (2,'host',1.14,.12,"But can you|guess what|it takes|to qualify?"),
 (3,'host',1.19,.05,"Meet our contestant!|She graduated|this morning."),
 (4,'host',1.13,.06,"Mechanical|engineering degree?"),
 (5,'grad',1.04,.2,"Got it!"),
 (6,'host',1.12,.06,"Three summer|internships?"),
 (7,'grad',1.08,.1,"Even kept|the badges!"),
 (8,'host',1.14,.06,"So how many|years of|experience does|the job require?"),
 (9,'host',1,.16,"Is it zero,|one, or five?"),
 (10,'host',1.04,2.19,"Lock it in!"),
 (11,'grad',1.12,.08,"It's a new|grad job.|I'm going|with zero!"),
 (12,'host',1.06,.08,"Oh, that|sounded expensive."),
 (13,'host',1.04,.13,"The answer|is five.|Minimum."),
 (14,'grad',1.04,.04,"Wait, do|my internships|count?"),
 (15,'host',1.11,.11,"Let's check|the fine print."),
 (19,'host',1.12,.21,"Five years|of non-internship|experience.|So, no."),
 (16,'grad',1.05,.07,"Can I phone|a friend?"),
 (17,'host',1.05,.08,"Who are|you calling?"),
 (18,'grad',.96,1.07,"Me.|In high school."),
]
FILMS={'lift':LIFT,'quiz':QUIZ}
CAST={'applicant':('am_michael','am_fenrir',.29),'host':('am_puck','am_eric',.27),'grad':('af_heart','af_bella',.34),'recruiter':('af_nicole','af_sarah',.55)}

def engine():
    import onnx
    import onnxruntime as rt
    from kokoro_onnx.tokenizer import Tokenizer
    # Include the model's own token durations for lip and caption timing.
    model=onnx.load('kokoro-v1.0.onnx')
    model.graph.output.append(onnx.helper.make_tensor_value_info('/encoder/Clip_output_0',onnx.TensorProto.FLOAT,[1,None]))
    opt=rt.SessionOptions();opt.intra_op_num_threads=5;opt.inter_op_num_threads=1
    sess=rt.InferenceSession(model.SerializeToString(),opt,providers=['CPUExecutionProvider'])
    bank=np.load('voices-v1.0.bin')
    voices={k:bank[a]*(1-f)+bank[b]*f for k,(a,b,f) in CAST.items()}
    return sess,Tokenizer(),voices

def perform(session,film):
    sess,tokenizer,voices=session
    lines=[]; track=[]; start=0
    for n,role,speed,pause,script in FILMS[film]:
        chunks=script.split('|')
        ph=tokenizer.phonemize(' '.join(chunks))
        tokens=tokenizer.tokenize(ph)
        args={'tokens':np.array([[0,*tokens,0]],dtype=np.int64),'style':voices[role][len(tokens)-1],'speed':np.array([speed],np.float32)}
        audio,d=sess.run(None,args); audio=audio.ravel(); d=d.ravel()
        edges=np.r_[0,np.cumsum(d)];edges*=len(audio)/edges[-1]
        voiced=np.flatnonzero(abs(audio)>.006)
        left=max(0,voiced[0]-1600);right=min(len(audio),voiced[-1]+2100)
        take=audio[left:right].copy()
        take*=min(.112/(np.mean(take**2)**.5),.94/max(abs(take)))
        take[:240]*=np.linspace(0,1,240);take[-480:]*=np.linspace(1,0,480)
        track.extend([take,np.zeros(round(pause*SR),np.float32)])
        # Match phrase starts even when eSpeak merges a contraction into its neighbor.
        starts=[i for i,ch in enumerate(ph) if ch!=' ' and (i==0 or ph[i-1]==' ')]
        total=len(script.replace('|',' ').split()); j=0; captions=[]
        for chunk in chunks:
            k=starts[round(j*len(starts)/total)]
            ts=max(0,(edges[k+1]-left)/SR-.045)
            captions.append([round(float(ts),4),chunk]);j+=len(chunk.split())
        captions[0][0]=0
        end=start+len(take)+len(track[-1])
        lines.append(dict(n=n,role=role,t=start/SR,end=end/SR,spoken=(start+len(take))/SR,caps=captions))
        print(f'{film} {n:2} {start/SR:5.2f} {(end-start)/SR:4.2f}s {ph}',flush=True)
        start=end
    sf.write(f'{film}-vo.flac',np.concatenate(track),SR)
    Path(f'{film}.json').write_text(json.dumps(lines,indent=1))

if __name__=='__main__':
    session=engine()
    for film in FILMS: perform(session,film)
