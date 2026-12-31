"""Retiming from the supplied script and detected narration pauses.
Cue boundaries are estimates snapped to quiet intervals, not forced word alignment.
"""
from pathlib import Path
import json,re,math,wave,subprocess
import build_demo as base
P=Path(__file__).resolve().parents[1]
voice=P/'audio/edited/S01E01-narration-edited.wav'
with wave.open(str(voice)) as w:duration=w.getnframes()/w.getframerate()
log=subprocess.run(['ffmpeg','-hide_banner','-i',str(voice),'-af','silencedetect=noise=-38dB:d=0.23','-f','null','-'],capture_output=True,text=True,check=True).stderr
pauses=[];start=None
for line in log.splitlines():
 m=re.search(r'silence_start: ([0-9.]+)',line)
 if m:start=float(m[1])
 m=re.search(r'silence_end: ([0-9.]+)',line)
 if m and start is not None:pauses.append((start,float(m[1])));start=None
sentences=[];weights=[]
for si,s in enumerate(base.T['scenes']):
 for sentence in re.findall(r'[^.?!]+[.?!]?',s['narration']):
  sentence=sentence.strip();sentences.append((si,sentence));weights.append(sum(c.isalnum() or '\u0d00'<=c<='\u0d7f' for c in sentence))
# Dynamic programming assigns increasing pause boundaries to sentence ends.
points=[0]+[(a+b)/2 for a,b in pauses]+[duration]
N=len(sentences);M=len(points);total=sum(weights)
dp={(0,0):(0,None)}
for i in range(1,N+1):
 expected=duration*sum(weights[:i])/total
 for j in ([M-1] if i==N else range(i,M-(N-i))):
  options=[]
  for k in range(i-1,j):
   if (i-1,k) not in dp:continue
   span=points[j]-points[k];want=duration*weights[i-1]/total
   cost=dp[i-1,k][0]+((span-want)/max(1,want))**2+0.15*((points[j]-expected)/2)**2
   if span<.45:cost+=100
   options.append((cost,k))
  if options:dp[i,j]=min(options)
indices=[];j=M-1
for i in range(N,0,-1):indices.append(j);j=dp[i,j][1]
indices=[0]+list(reversed(indices));boundaries=[points[j] for j in indices]
cues=[];scenes=[dict(s) for s in base.T['scenes']]
for i,(si,sentence) in enumerate(sentences):
 a,b=boundaries[i],boundaries[i+1];lines=base.wrap(sentence);groups=[' '.join(lines[j:j+2]) for j in range(0,len(lines),2)];ws=[len(x) for x in groups];now=a
 for text,n in zip(groups,ws):
  end=now+(b-a)*n/sum(ws);cues.append({'start':now,'end':max(now+.1,end-.03),'text':text});now=end
 if i==0 or sentences[i-1][0]!=si:scenes[si]['start']=round(a*24)/24
D=math.ceil((duration+.75)*24)/24
for i,s in enumerate(scenes):s['duration']=(scenes[i+1]['start'] if i<5 else D)-s['start']
assert all(s['duration']>0 for s in scenes)
assert ''.join(''.join(c['text'].split()) for c in cues)==''.join(''.join(s['narration'].split()) for s in scenes)
t={'width':1080,'height':1920,'fps':24,'duration':D,'narration':'audio/edited/S01E01-narration-edited.wav','timing_method':'Script-length sentence estimates snapped to detected waveform pauses; native-language listening review remains pending. Speech-recognition alignment was unreliable and is not used.','scenes':scenes}
(P/'source/timeline-narrated.json').write_text(json.dumps(t,ensure_ascii=False,indent=2)+'\n');(P/'source/captions-narrated.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'duration':D,'scene_starts':[s['start'] for s in scenes],'captions':len(cues)},indent=2))
