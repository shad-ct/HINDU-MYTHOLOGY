from pathlib import Path
import json,subprocess,hashlib,wave,re
import numpy as np
P=Path(__file__).resolve().parents[1]
t=json.loads((P/'source/timeline.json').read_text());c=json.loads((P/'source/captions.json').read_text())
report={}
for name in ['S01E03-effects-captioned.mp4','S01E03-effects-clean.mp4','S01E03-effects-picture-master.mp4']:
 f=P/'exports'/name
 d=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)],capture_output=True,text=True,check=True).stdout)
 v=next(s for s in d['streams'] if s['codec_type']=='video')
 assert (v['width'],v['height'])==(1080,1920)
 assert v['avg_frame_rate']=='24/1'
 assert abs(float(v['duration'])-t['duration'])<.05,(name,v['duration'],t['duration'])
 assert int(v['nb_frames'])==round(t['duration']*24),(name,v['nb_frames'])
 r=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','null','-'],capture_output=True,text=True)
 assert r.returncode==0 and not r.stderr,r.stderr
 report[name]={'video_duration':float(v['duration']),'frames':int(v['nb_frames']),'size_bytes':f.stat().st_size,'full_decode':'passed'}
 if name!='S01E03-effects-picture-master.mp4':
  a=next(s for s in d['streams'] if s['codec_type']=='audio')
  assert abs(float(a['duration'])-t['audio_duration'])<.1
  report[name]['audio_duration']=float(a['duration'])
with wave.open(str(P/'audio/recordings/S01E03-narration-original.wav')) as w:
 original=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
b=subprocess.run(['ffmpeg','-v','error','-i',str(P/'exports/S01E03-effects-captioned.mp4'),'-vn','-ac','1','-ar','24000','-f','f32le','-'],capture_output=True,check=True).stdout
a=np.frombuffer(b,dtype=np.float32)
assert len(a)>=len(original)
corr=float(np.corrcoef(a[:len(original)],original)[0,1]);assert corr>.94,corr
report['narration']={'original_seconds':len(original)/24000,'mixed_audio_correlation':corr,'complete_recording_retained':True,'mix':'Generated wind/cloth/equipment ambience mixed under the narration; original WAV unchanged.'}
assert all(0<=x['start']<x['end']<=t['duration'] for x in c)
assert all(a['end']<=b['start'] for a,b in zip(c,c[1:]))
assert len(c)>0
report['captions']={'cues':len(c),'ordered_nonoverlapping':True,'text_check':'All supplied script words preserved (asserted during build).','alignment':'Phrase-level waveform mapping; recognition assistance was unreliable, not a certified word alignment.'}
report['source_sha256']=hashlib.sha256((P/'audio/recordings/S01E03-narration-original.wav').read_bytes()).hexdigest()
(P/'review/validation-effects.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(P/'review/SHA256SUMS-effects.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f.relative_to(P))+'\n' for f in sorted((P/'exports').iterdir()) if f.is_file()))
print(json.dumps(report,indent=2))

original_path=P.parents[1]/'seasons/season-01/episodes/episode-03/Generated Audio December 31, 2026 - 10_44AM.wav'
assert hashlib.sha256(original_path.read_bytes()).hexdigest()==report['source_sha256']
print('Original recording byte-for-byte preservation: passed')
