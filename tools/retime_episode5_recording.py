#!/usr/bin/env python3
"""Map the earlier cue plan to the new user recording with local acoustic DTW.
No audio is retimed. Cue mapping is a production estimate, not certified word alignment.
"""
from pathlib import Path
import json,wave,math,re,hashlib,subprocess
import numpy as np
from scipy import signal,fft,ndimage
R=Path(__file__).resolve().parents[1];EP=R/'seasons/season-01/episodes/episode-05';OLD=EP/'ep5-antigravity';P=EP/'production';FPS=24
NEW=P/'audio/recordings/S01E05-narration-2_47PM-original.wav';OLDVOICE=OLD/'audio/recordings/S01E05-narration-original.wav'
def pcm(path):
 with wave.open(str(path)) as w:
  assert w.getsampwidth()==2 and w.getnchannels()==1
  sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
 return x,sr

def features(path):
 x,sr=pcm(path);duration=len(x)/sr;x=signal.resample_poly(x,2,3) if sr==24000 else signal.resample_poly(x,16000,sr)
 f,t,z=signal.stft(x,fs=16000,nperseg=512,noverlap=192,boundary='zeros');power=abs(z)**2
 mel=lambda h:2595*np.log10(1+h/700)
 hz=lambda m:700*(10**(m/2595)-1)
 centers=hz(np.linspace(mel(60),mel(7600),42));bank=np.zeros((40,len(f)))
 for i in range(40):bank[i]=np.maximum(0,np.minimum((f-centers[i])/(centers[i+1]-centers[i]),(centers[i+2]-f)/(centers[i+2]-centers[i+1])))
 logs=np.log(bank@power+1e-10);mf=fft.dct(logs,type=2,axis=0,norm='ortho')[1:20].T
 db=10*np.log10(np.sum(power,axis=0)+1e-12);voiced=db>-45
 mf=(mf-np.mean(mf[voiced],axis=0))/(np.std(mf[voiced],axis=0)+.5);mf[~voiced]=0
 feat=np.column_stack([mf,np.clip((db+55)/25,0,2)*2]).astype(np.float32)
 return feat,t,duration

def main():
 a,ta,old_d=features(OLDVOICE);b,tb,new_d=features(NEW);n,m=len(a),len(b);band=300
 dp=np.full((n+1,m+1),np.inf,dtype=np.float32);ptr=np.zeros((n+1,m+1),dtype=np.uint8);dp[0,0]=0
 for i in range(1,n+1):
  expected=i*m/n;lo=max(1,int(expected-band));hi=min(m,int(expected+band))
  cost=np.mean((b[lo-1:hi]-a[i-1])**2,axis=1)
  for j,c in zip(range(lo,hi+1),cost):
   vals=[dp[i-1,j-1],dp[i-1,j]+.04,dp[i,j-1]+.04];k=int(np.argmin(vals));dp[i,j]=c+vals[k];ptr[i,j]=k+1
 path=[];i,j=n,m
 while i>0 and j>0:
  path.append((i-1,j-1));k=ptr[i,j]
  if k==1:i-=1;j-=1
  elif k==2:i-=1
  elif k==3:j-=1
  else:raise RuntimeError('DTW path did not connect')
 mapping=np.zeros(n);group={}
 for i,j in path:group.setdefault(i,[]).append(tb[j])
 for i in range(n):mapping[i]=np.median(group.get(i,[mapping[i-1] if i else 0]))
 mapping=np.maximum.accumulate(ndimage.median_filter(mapping,size=5));mapping[0]=0;mapping[-1]=new_d
 def translate(t):return float(np.interp(t,ta,mapping,left=0,right=new_d))
 timing=json.loads((OLD/'source/phrase-timing.json').read_text())
 for row in timing:row['start']=round(translate(row['start']),3);row['end']=round(translate(row['end']),3)
 assert all(x['start']<x['end']<=new_d for x in timing)
 assert all(x['end']<=y['start'] for x,y in zip(timing,timing[1:]))
 (P/'source/phrase-timing.json').write_text(json.dumps(timing,ensure_ascii=False,indent=2)+'\n')
 cues=json.loads((OLD/'source/scene-starts.json').read_text());assets=json.loads((P/'source/image-manifest.json').read_text());duration=math.ceil((new_d+.75)*FPS)/FPS;scenes=[]
 for i,c in enumerate(cues):
  start=round(translate(c['start'])*FPS)/FPS if i else 0
  scenes.append({'id':c['id'],'start':start,'image':'assets/'+Path(assets[i]['asset']).name,'description':c['description']})
 for i,c in enumerate(scenes):c['duration']=(scenes[i+1]['start'] if i+1<len(scenes) else duration)-c['start']
 timeline={'episode':'S01E05','width':1080,'height':1920,'fps':FPS,'audio_duration':new_d,'duration':duration,'audio':'audio/recordings/'+NEW.name,'scenes':scenes,'timing_method':'Acoustic MFCC dynamic-time-warping from the earlier local recording/cue plan to the supplied 2_47PM recording. Audio is not stretched; phrase timings remain estimates requiring listening review.'}
 (P/'source/timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+'\n')
 cfg=json.loads((OLD/'source/sfx-cues.json').read_text())
 for c in cfg['cues']:c['anchor_sec']=round(translate(c['anchor_sec']),4)
 (P/'source/sfx-cues.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n')
 report={'old_recording_seconds':old_d,'new_recording_seconds':new_d,'new_sha256':hashlib.sha256(NEW.read_bytes()).hexdigest(),'mean_acoustic_cost':float(dp[n,m]/len(path)),'scene_starts':[c['start'] for c in scenes],'method':timeline['timing_method'],'mapping_samples':[[round(float(t),3),round(float(v),3)] for t,v in zip(ta[::10],mapping[::10])]}
 (P/'review/recording-retiming.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='mapping_samples'},ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__':main()
