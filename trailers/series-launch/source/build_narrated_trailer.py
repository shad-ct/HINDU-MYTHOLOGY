from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,subprocess,math
from PIL import Image,ImageOps,ImageDraw
import build_trailer as art
P=Path(__file__).resolve().parents[1];FPS=24
D=math.ceil((33.21+.75)*24)/24
# Estimated phrase timing from recorded pauses; no word-perfect alignment claimed.
phrases=[(0,3.61,'ഒരു തീരുമാനത്തിന് ഒരു ലോകത്തെ മാറ്റാൻ കഴിയുമോ?'),(4.44,6.08,'ത്യാഗത്തിന്റെ വില.'),(6.08,8.05,'ഭക്തിയുടെ കരുത്ത്.'),(8.05,10.17,'സ്നേഹത്തിന്റെ ആഴം.'),(10.17,13.18,'ധർമ്മവും ശക്തിയും.'),(13.18,15.76,'ജ്ഞാനവും അന്വേഷണവും.'),(16.79,20.61,'മഹാഭാരതം മുതൽ കേരളത്തിന്റെ നാട്ടുകഥകൾ വരെ...'),(21.51,25.63,'ഓരോ കഥയ്ക്കുള്ളിലും, നമ്മളെ കാത്തിരിക്കുന്ന ഒരു ചോദ്യം.'),(26.55,27.82,'കഥാനേരം.'),(28.0,30.78,'മലയാളത്തിൽ, പുതിയൊരു കാഴ്ചയിൽ.'),(31.34,32.3,'ഉടൻ വരുന്നു.'),(32.3,33.21,'കൂടെ ചേരൂ.')]
def wrap(t):
 lines=[];line='';f=art.font(44)
 for w in t.split():
  n=(line+' '+w).strip()
  if line and f.getlength(n)>880:lines.append(line);line=w
  else:line=n
 if line:lines.append(line)
 return lines
cues=[]
for a,b,t in phrases:
 lines=wrap(t);groups=[' '.join(lines[i:i+2]) for i in range(0,len(lines),2)];total=sum(len(g) for g in groups);now=a
 for g in groups:
  end=now+(b-a)*len(g)/total;cues.append((now,end,g));now=end
header='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Malayalam,44,&H00EEE5D6,&H00EEE5D6,&H00111A1C,&H80000000,0,0,0,0,100,100,0,0,1,2,0,2,95,95,230,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
def assclock(t):
 c=round(t*100);return f'{c//360000}:{c//6000%60:02}:{c//100%60:02}.{c%100:02}'
rows=[]
for a,b,t in cues:
 text='\\N'.join(wrap(t));rows.append(f'Dialogue: 0,{assclock(a)},{assclock(b)},Default,,0,0,0,,{{\\fad(60,60)}}{text}')
(P/'source/captions-narrated.ass').write_text(header+'\n'.join(rows)+'\n')
(P/'exports/captions-narrated-ml.srt').write_text('\n\n'.join(f'{i+1}\n{art.clock(a)} --> {art.clock(b)}\n'+ '\n'.join(wrap(t)) for i,(a,b,t) in enumerate(cues))+'\n')
art.baseplate().save(P/'assets/narration-branding.png')
im=Image.new('RGB',(1080,1920),art.BG)
for i,n in enumerate([1,2,3,5]):im.paste(ImageOps.fit(Image.open(P/f'assets/season-{n:02}.png'),(270,1080),centering=(.5,.23)),(i*270,0))
im=im.convert('RGBA');ov=Image.new('RGBA',im.size);d=ImageDraw.Draw(ov)
for y in range(600,1920):d.line((0,y,1080,y),fill=(17,26,28,min(255,int(255*(y-600)/500))))
art.center(d,1160,'കഥാനേരം',105,True);d.line((450,1350,630,1350),fill=art.GOLD,width=3);art.center(d,1400,'കഥകൾക്കപ്പുറം...',44)
Image.alpha_composite(im,ov).convert('RGB').save(P/'assets/end-card-narrated.jpg',quality=96)
breaks=[0,3.61,6.08,8.05,10.17,11.67,13.18,14.5,15.76,18.5,20.61,23.15,25.63,D]
breaks=[round(t*24)/24 for t in breaks];images=['opening-ekalavya.png','season-01.png','season-02.png','season-03.png','season-04.png','season-05.png','season-06.png','season-08.png','season-07.png','season-04.png','season-08.png','season-01.png','end-card-narrated.jpg']
shots=[dict(index=i,start=breaks[i],duration=breaks[i+1]-breaks[i],image=im) for i,im in enumerate(images)]
(P/'source/timeline-narrated.json').write_text(json.dumps({'duration':D,'voice_duration':33.21,'voice_speed':1,'timing_method':'Phrase estimates guided by detected pauses; not word-perfect alignment','shots':shots,'captions':[dict(start=a,end=b,text=t) for a,b,t in cues]},ensure_ascii=False,indent=2)+'\n')
def render(s):
 i=s['index'];frames=round(s['duration']*24);target=P/f'review/narrated-clip-{i:02}.mp4'
 graph=f"[0:v]scale=1200:-1,zoompan=z='1.01+0.035*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s=1080x1920:fps=24,setsar=1[p];[p][1:v]overlay=0:0,setpts=PTS+{s['start']}/TB,ass=source/captions-narrated.ass,setpts=PTS-STARTPTS,format=yuv420p[v]"
 if not target.exists():subprocess.run(['ffmpeg','-v','error','-y','-filter_complex_threads','1','-i',str(P/'assets'/s['image']),'-i',str(P/'assets/narration-branding.png'),'-filter_complex',graph,'-map','[v]','-frames:v',str(frames),'-c:v','libx264','-preset','fast','-crf','19','-threads','2',str(target)],cwd=P,check=True)
 print(f'Voiced clip {i+1}/13 ready',flush=True)
with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(render,shots))
(P/'review/narrated-concat.txt').write_text(''.join("file 'narrated-clip-%02d.mp4'\n"%s['index'] for s in shots))
score=next((P/'audio').glob('music-*.wav'))
af=f'[1:a]apad,atrim=0:{D},loudnorm=I=-18:LRA=11:TP=-2,aresample=48000,asplit=2[voice][control];[2:a]atempo={45/D},apad,atrim=0:{D},loudnorm=I=-32:LRA=11:TP=-3,aresample=48000,afade=t=out:st={D-2}:d=2[bed];[bed][control]sidechaincompress=threshold=0.035:ratio=6:attack=20:release=300[duck];[voice][duck]amix=inputs=2:normalize=0,alimiter=limit=0.95:level=0[a]'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(P/'review/narrated-concat.txt'),'-i',str(P/'audio/recordings/trailer-narration-original.wav'),'-i',str(score),'-filter_complex',af,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-ar','48000','-b:a','192k','-t',str(D),'-movflags','+faststart',str(P/'exports/Kathaneram-series-trailer-narrated.mp4')],check=True)
print('Narrated trailer complete',flush=True)
