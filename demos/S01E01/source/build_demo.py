#!/usr/bin/env python3
"""Rebuild the captioned demo, silent picture master, covers and timed captions.
Requires Python 3 + Pillow (RAQM), ffmpeg/libass, Noto Malayalam fonts.
Run from any folder: python3 /absolute/path/to/source/build_demo.py
Optional --voice /absolute/path/to/narration.wav mixes a recorded narrator.
Retiming source/timeline.json is required when voice timing differs.
"""
from pathlib import Path
import argparse, json, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=Path(__file__).resolve().parents[1]
T=json.loads((ROOT/'source/timeline.json').read_text())
W,H,FPS=T['width'],T['height'],T['fps']
FONT='/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf'
BOLD='/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf'
SERIF='/usr/share/fonts/truetype/noto/NotoSerifMalayalam-Bold.ttf'
def font(size,bold=False): return ImageFont.truetype(BOLD if bold else FONT,size)
def run(args):
 r=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],cwd=ROOT,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr)
def clock(t,ass=False):
 if ass:
  cs=round(t*100);return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def wrap(text,size=48,width=880):
 f=font(size); lines=[];line=''
 for word in text.split():
  cand=(line+' '+word).strip()
  if f.getlength(cand)>width and line:lines.append(line);line=word
  else:line=cand
 if line:lines.append(line)
 return lines
def captions():
 cues=[]
 for s in T['scenes']:
  sentences=[]
  for sentence in re.findall(r'[^.?!]+[.?!]?',s['narration']):
   lines=wrap(sentence.strip())
   sentences.extend(' '.join(lines[j:j+2]) for j in range(0,len(lines),2))
  lengths=[len(x.strip()) for x in sentences]; total=sum(lengths); now=s['start']+.25
  usable=s['duration']-.65
  for x,n in zip(sentences,lengths):
   end=now+usable*n/total;cues.append((now,end,x.strip()));now=end
 srt='\n\n'.join(f'{i+1}\n{clock(a)} --> {clock(b)}\n'+ '\n'.join(wrap(c)) for i,(a,b,c) in enumerate(cues))+'\n'
 (ROOT/'exports/captions-ml.srt').write_text(srt)
 header='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Malayalam,48,&H00EEE5D6,&H00EEE5D6,&H00131A1B,&H80000000,0,0,0,0,100,100,0,0,1,2.4,0,2,95,95,260,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 rows=[]
 for a,b,c in cues:
  text='\\N'.join(wrap(c))
  rows.append(f'Dialogue: 0,{clock(a,True)},{clock(b,True)},Default,,0,0,0,,{{\\fad(140,140)}}{text}')
 (ROOT/'source/captions-ml.ass').write_text(header+'\n'.join(rows)+'\n')
 return cues
def overlay():
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 for y in range(H):
  a=int(220*max(0,(y-1130)/(H-1130)))
  if y<300:a=int(145*(1-y/300))
  if a:d.line((0,y,W,y),fill=(13,20,20,a))
 d.text((76,84),'കഥാനേരം',font=font(38,True),fill='#EEE5D6')
 d.text((W-76,89),'S01 / E01',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22),anchor='ra',fill='#D1B37C')
 d.line((76,158,W-76,158),fill=(184,148,80,160),width=2)
 d.text((76,170),'മഹാഭാരതം',font=font(24),fill='#CDB88D')
 d.line((W//2-28,1420,W//2+28,1420),fill='#B89450',width=3)
 d.text((W//2,1800),'ഏകലവ്യൻ',font=font(26),anchor='mm',fill='#CDB88D')
 im.save(ROOT/'assets/branding-overlay.png')
def covers():
 im=ImageOps.fit(Image.open(ROOT/'assets/shot-01.png'),(W,H)).convert('RGBA')
 ov=Image.new('RGBA',(W,H));d=ImageDraw.Draw(ov)
 for y in range(H):
  a=int(245*max(0,(y-840)/(H-840)));d.line((0,y,W,y),fill=(14,22,22,a))
 d.text((76,85),'കഥാനേരം',font=font(40,True),fill='#EEE5D6')
 d.text((76,1210),'ഏകലവ്യൻ',font=ImageFont.truetype(SERIF,100),fill='#EEE5D6')
 d.line((80,1390,220,1390),fill='#B89450',width=4)
 d.text((76,1440),'കഴിവിന്',font=font(64,True),fill='#EEE5D6')
 d.text((76,1540),'ചോദിച്ച വില',font=font(64,True),fill='#EEE5D6')
 d.text((76,1760),'മഹാഭാരതം  /  01',font=font(30),fill='#CDB88D')
 Image.alpha_composite(im,ov).convert('RGB').save(ROOT/'exports/cover-portrait.jpg',quality=95)
 land=Image.new('RGB',(1920,1080),'#111b1b')
 portrait=ImageOps.fit(Image.open(ROOT/'assets/shot-01.png'),(920,1080),centering=(.5,.25))
 land.paste(portrait,(1000,0));d=ImageDraw.Draw(land)
 d.text((90,100),'കഥാനേരം',font=font(38,True),fill='#CDB88D')
 d.text((90,310),'ഏകലവ്യൻ',font=ImageFont.truetype(SERIF,82),fill='#EEE5D6')
 d.text((90,500),'കഴിവിന്',font=font(68,True),fill='#EEE5D6')
 d.text((90,610),'ചോദിച്ച വില',font=font(68,True),fill='#EEE5D6')
 d.line((90,800,280,800),fill='#B89450',width=4)
 d.text((90,870),'മഹാഭാരതം  /  01',font=font(30),fill='#CDB88D')
 land.save(ROOT/'exports/thumbnail-landscape.jpg',quality=95)
def render(voice=None):
 if voice:
  result=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(Path(voice).resolve())],capture_output=True,text=True,check=True)
  if float(result.stdout)>60:
   raise ValueError('Narration exceeds this 60-second demo. Retime and extend the picture before mixing; speech will not be truncated automatically.')
 captions();overlay();covers()
 for i,s in enumerate(T['scenes']):
  target=ROOT/f'review/scene-{i+1:02}.mp4'
  frames=round(s['duration']*FPS)
  # Subtle optical push; the authored still remains anatomically unchanged.
  zoom=f"scale=1200:-1,zoompan=z='1.0+0.045*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s={W}x{H}:fps={FPS},setsar=1"
  graph=f'[0:v]{zoom}[pic];[pic][1:v]overlay=0:0,fade=t=in:st=0:d=0.25,fade=t=out:st={s["duration"]-.25}:d=0.25,format=yuv420p[v]'
  if not target.exists():
   run(['-i',s['image'],'-i','assets/branding-overlay.png','-filter_complex',graph,'-map','[v]','-frames:v',frames,'-c:v','libx264','-preset','fast','-crf','19','-threads','4',target])
  print(f'Scene {i+1}/6 ready',flush=True)
 (ROOT/'review/concat.txt').write_text(''.join(f"file 'scene-{i+1:02}.mp4'\n" for i in range(6)))
 run(['-f','concat','-safe','0','-i','review/concat.txt','-c','copy','-movflags','+faststart','exports/S01E01-picture-master.mp4'])
 music=next((ROOT/'audio').glob('music-*.wav'))
 args=['-i','exports/S01E01-picture-master.mp4','-i',music]
 if voice:
  args+=['-i',Path(voice).resolve()]
  af='[1:a]atrim=0:60,volume=0.15,afade=t=in:d=1,afade=t=out:st=57:d=3[bed];[2:a]apad,atrim=0:60[voice];[voice][bed]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]'
 else:af='[1:a]atrim=0:60,loudnorm=I=-22:LRA=11:TP=-2,afade=t=in:d=1,afade=t=out:st=57:d=3[a]'
 args+=['-filter_complex',"[0:v]ass=source/captions-ml.ass[v];"+af,'-map','[v]','-map','[a]','-t',60,'-c:v','libx264','-preset','fast','-crf','19','-threads','4','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart','exports/S01E01-narrated.mp4' if voice else 'exports/S01E01-demo.mp4']
 run(args)
 print('Video exports complete',flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--voice');args=ap.parse_args();render(args.voice)
