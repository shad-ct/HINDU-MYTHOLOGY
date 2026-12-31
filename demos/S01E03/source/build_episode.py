#!/usr/bin/env python3
"""Reproducible audio-first S01E03 render; original recording never modified."""
from pathlib import Path
import json,re,subprocess,wave,math,hashlib,time
from PIL import Image, ImageDraw, ImageFont, ImageOps
P=Path(__file__).resolve().parents[1]
PROJECT=P.parents[1]
EP=PROJECT/'seasons/season-01/episodes/episode-03'
VOICE=P/'audio/recordings/S01E03-narration-original.wav'
FONT='/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf'
BOLD='/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf'
W,H,FPS=1080,1920,24

def run(args):
 r=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],cwd=P,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr)

def clock(t,ass=False):
 if ass:
  n=round(t*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
 n=round(t*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'

def wrap(s,size=50,width=870):
 font=ImageFont.truetype(FONT,size);out=[];line=''
 for word in s.split():
  n=(line+' '+word).strip()
  if line and font.getlength(n)>width:out.append(line);line=word
  else:line=n
 if line:out.append(line)
 return out

def prepare():
 with wave.open(str(VOICE)) as w: duration=w.getnframes()/w.getframerate()
 paragraphs=[re.sub(r'<[^>]+>\s*','',s).strip() for s in (P/'source/narration-tagged-ml.txt').read_text().strip().split('\n\n')]
 assert len(paragraphs)==6
 # Timing is saved independently; phrase boundaries reflect waveform and ASR inspection.
 timing=json.loads((P/'source/phrase-timing.json').read_text())
 cues=[]
 for row in timing:
  a,b,text=row['start'],row['end'],row['text']
  lines=wrap(text)
  chunks=[' '.join(lines[i:i+2]) for i in range(0,len(lines),2)]
  total=sum(len(c) for c in chunks);now=a
  for chunk in chunks:
   end=now+(b-a)*len(chunk)/total
   cues.append({'start':round(now,3),'end':round(end,3),'text':chunk});now=end
 assert ''.join(''.join(c['text'].split()) for c in cues)==''.join(''.join(s.split()) for s in paragraphs)
 starts=json.loads((P/'source/scene-starts.json').read_text())
 frames=math.ceil(duration*FPS);D=frames/FPS
 scenes=[{'id':f'S01E03-SH{i+1:02}','start':starts[i],'duration':(starts[i+1] if i<5 else D)-starts[i],'image':f'assets/shot-{i+1:02}.png','narration':paragraphs[i]} for i in range(6)]
 timeline={'width':W,'height':H,'fps':FPS,'audio_duration':duration,'duration':D,'audio':'audio/recordings/S01E03-narration-original.wav','timing_method':'Recorded waveform pauses and speech-recognition-assisted phrase mapping; manually inspected mapping, not certified word-level forced alignment.','scenes':scenes}
 (P/'source/timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+'\n')
 (P/'source/captions.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2)+'\n')
 srt='\n\n'.join(f'{i+1}\n{clock(c["start"])} --> {clock(c["end"])}\n'+'\n'.join(wrap(c['text'])) for i,c in enumerate(cues))+'\n'
 (P/'exports/S01E03-captions-ml.srt').write_text(srt)
 (P/'exports/S01E03-captions-ml.vtt').write_text('WEBVTT\n\n'+re.sub(r'(\d{2}:\d{2}:\d{2}),(\d{3})',r'\1.\2',srt))
 header='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Malayalam,50,&H00EEE5D6,&H00EEE5D6,&H00131A1B,&H80000000,0,0,0,0,100,100,0,0,1,2.5,1,2,100,130,285,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 rows=[]
 for c in cues:
  txt='\\N'.join(wrap(c['text']))
  rows.append(f'Dialogue: 0,{clock(c["start"],True)},{clock(c["end"],True)},Default,,0,0,0,,{{\\fad(60,60)}}{txt}')
 (P/'source/captions.ass').write_text(header+'\n'.join(rows)+'\n')
 return timeline,cues

def branding():
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 for y in range(H):
  alpha=int(205*max(0,(y-1180)/(H-1180)))
  if y<240:alpha=max(alpha,int(125*(1-y/240)))
  if alpha:d.line((0,y,W,y),fill=(13,20,20,alpha))
 d.text((70,65),'കഥാനേരം',font=ImageFont.truetype(BOLD,36),fill='#EEE5D6')
 d.text((W-90,80),'S01 / E03',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22),anchor='ra',fill='#D1B37C')
 d.line((72,142,W-90,142),fill=(184,148,80,160),width=2)
 d.text((W//2,1780),'അഭിമന്യു',font=ImageFont.truetype(FONT,27),anchor='mm',fill='#CDB88D')
 im.save(P/'assets/branding-overlay.png')

def cover():
 im=ImageOps.fit(Image.open(P/'assets/shot-01.png'),(W,H)).convert('RGBA')
 ov=Image.new('RGBA',(W,H));d=ImageDraw.Draw(ov)
 for y in range(H):d.line((0,y,W,y),fill=(13,20,20,int(240*max(0,(y-850)/(H-850)))))
 d.text((75,80),'കഥാനേരം',font=ImageFont.truetype(BOLD,40),fill='#EEE5D6')
 d.text((75,1250),'അഭിമന്യു',font=ImageFont.truetype(BOLD,92),fill='#EEE5D6')
 d.line((80,1410,240,1410),fill='#B89450',width=4)
 d.text((75,1460),'ചക്രവ്യൂഹത്തിൽ',font=ImageFont.truetype(BOLD,58),fill='#EEE5D6')
 d.text((75,1560),'ഒറ്റപ്പെട്ട വീരൻ',font=ImageFont.truetype(BOLD,58),fill='#EEE5D6')
 d.text((75,1770),'മഹാഭാരതം  /  03',font=ImageFont.truetype(FONT,30),fill='#CDB88D')
 Image.alpha_composite(im,ov).convert('RGB').save(P/'exports/S01E03-cover.jpg',quality=95)

def render():
 t,cues=prepare();branding();cover()
 for i,s in enumerate(t['scenes']):
  deadline=time.monotonic()+600
  if not (P/s['image']).exists():print('Waiting for '+s['image'],flush=True)
  while not (P/s['image']).exists():
   if time.monotonic()>deadline:raise RuntimeError('Missing scene image: '+s['image'])
   time.sleep(1)
  frames=round((s['start']+s['duration'])*FPS)-round(s['start']*FPS)
  direction=1 if i%2==0 else -1
  z=f'1.0+0.035*on/{frames}' if direction==1 else f'1.035-0.035*on/{frames}'
  vf=f"scale=1200:2134:force_original_aspect_ratio=increase,crop=1200:2134,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s=1080x1920:fps=24,setsar=1"
  graph=f'[0:v]{vf}[pic];[pic][1:v]overlay=0:0,format=yuv420p[v]'
  target=P/f'review/scene-{i+1:02}.mp4'
  valid=False
  if target.exists():
   probe=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(target)],capture_output=True,text=True)
   try:valid=probe.returncode==0 and abs(float(probe.stdout)-frames/FPS)<.05
   except ValueError:pass
  if not valid:
   run(['-threads','1','-i',P/s['image'],'-i',P/'assets/branding-overlay.png','-filter_complex_threads','2','-filter_complex',graph,'-map','[v]','-frames:v',frames,'-c:v','libx264','-preset','veryfast','-crf','19','-threads','4',target])
  print(f'Scene {i+1}/6 rendered',flush=True)
 (P/'review/concat.txt').write_text(''.join(f"file 'scene-{i+1:02}.mp4'\n" for i in range(6)))
 run(['-f','concat','-safe','0','-i','review/concat.txt','-c','copy','exports/S01E03-picture-master.mp4'])
 # Full supplied narration, no retiming or music; only pad the final fraction of a frame.
 for captioned in [False,True]:
  args=['-i','exports/S01E03-picture-master.mp4','-i',VOICE]
  if captioned:args+=['-vf','ass=source/captions.ass','-c:v','libx264','-preset','veryfast','-crf','19','-threads','4']
  else:args+=['-c:v','copy']
  name='S01E03-captioned.mp4' if captioned else 'S01E03-clean.mp4'
  args+=['-map','0:v:0','-map','1:a:0','-af','apad','-t',t['duration'],'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','exports/'+name]
  run(args);print(name+' ready',flush=True)
 print(json.dumps({'duration':t['duration'],'caption_cues':len(cues)},indent=2),flush=True)

if __name__=='__main__':render()
