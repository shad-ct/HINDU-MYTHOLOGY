#!/usr/bin/env python3
"""Rebuild the 45s music-led Malayalam Shorts trailer from saved assets.
Python 3 + Pillow/RAQM, FFmpeg/libx264 and Noto Malayalam fonts required.
No network or generator calls are needed to rebuild.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,json,math
from PIL import Image,ImageDraw,ImageFont,ImageOps

P=Path(__file__).resolve().parents[1];W,H,FPS=1080,1920,24
GOLD='#C6A56A';WHITE='#EEE5D6';BG='#111A1C'
F='/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf'
B='/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf'
S='/usr/share/fonts/truetype/noto/NotoSerifMalayalam-Bold.ttf'
def font(n,bold=False):return ImageFont.truetype(B if bold else F,n)
def center(d,y,text,n=70,bold=False,color=WHITE):
 f=font(n,bold)
 while f.getlength(text)>890:n-=2;f=font(n,bold)
 d.text((W/2,y),text,font=f,anchor='mt',fill=color,stroke_width=0)
def baseplate():
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 for y in range(H):
  a=int(225*max(0,(y-1100)/820))
  if y<230:a=int(125*(1-y/230))
  if a:d.line((0,y,W,y),fill=(13,21,22,a))
 d.text((76,84),'കഥാനേരം',font=font(32,True),fill=WHITE)
 d.line((76,148,230,148),fill=GOLD,width=2)
 return im
def makeplate(name,headline='',sub='',number=None):
 im=baseplate();d=ImageDraw.Draw(im)
 if number:d.text((970,88),number,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25),anchor='rt',fill=GOLD)
 if headline:
  d.line((W/2-28,1390,W/2+28,1390),fill=GOLD,width=3)
  center(d,1440,headline,100,True)
 if sub:center(d,1600,sub,36,False,GOLD)
 im.save(P/f'assets/{name}.png')
def layouts():
 prompts=json.loads((P/'source/image-prompts.json').read_text())
 for i,s in enumerate(prompts):makeplate(f'title-{i+1:02}',s['word'],s['title'],f'{i+1:02}')
 for i,text in enumerate(['ഒരു തീരുമാനം.','ഒരു ത്യാഗം.','ഒരു ചോദ്യം.']):makeplate(f'intro-{i+1}',text)
 makeplate('recap-a','കാലം മാറും.')
 makeplate('recap-b','ചോദ്യങ്ങൾ ശേഷിക്കും.')
 # Designed title card: photographic panels above a dark typesetting field.
 im=Image.new('RGB',(W,H),BG)
 for i,season in enumerate([1,2,3,5]):
  art=ImageOps.fit(Image.open(P/f'assets/season-{season:02}.png'),(270,1090),centering=(.5,.23));im.paste(art,(270*i,0))
 im=im.convert('RGBA');ov=Image.new('RGBA',(W,H));d=ImageDraw.Draw(ov)
 for y in range(H):
  if y>600:d.line((0,y,W,y),fill=(17,26,28,min(255,int(255*(y-600)/500))))
 center(d,1150,'കഥാനേരം',105,True)
 d.line((W/2-90,1350,W/2+90,1350),fill=GOLD,width=3)
 center(d,1415,'കഥകൾക്കപ്പുറം...',49)
 center(d,1560,'ഉടൻ വരുന്നു',42,True,GOLD)
 center(d,1690,'കൂടെ ചേരൂ. സബ്സ്ക്രൈബ് ചെയ്യൂ.',31)
 Image.alpha_composite(im,ov).convert('RGB').save(P/'assets/end-card.jpg',quality=96)
 # Portrait cover with same series identity and readable promise.
 im=Image.open(P/'assets/end-card.jpg').convert('RGB');im.save(P/'exports/cover-portrait.jpg',quality=96)
 land=Image.new('RGB',(1920,1080),BG)
 for i,n in enumerate([1,2,3,5]):land.paste(ImageOps.fit(Image.open(P/f'assets/season-{n:02}.png'),(240,1080),centering=(.5,.25)),(960+i*240,0))
 d=ImageDraw.Draw(land);d.text((80,290),'കഥാനേരം',font=font(105,True),fill=WHITE)
 d.line((84,490,280,490),fill=GOLD,width=4)
 d.text((84,570),'കഥകൾക്കപ്പുറം...',font=font(54),fill=WHITE)
 d.text((84,780),'ഉടൻ വരുന്നു',font=font(36,True),fill=GOLD)
 land.save(P/'exports/thumbnail-landscape.jpg',quality=96)
def clock(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def plan():
 shots=[]
 for i,text in enumerate(['ഒരു തീരുമാനം.','ഒരു ത്യാഗം.','ഒരു ചോദ്യം.']):shots.append(dict(image='assets/opening-ekalavya.png',plate=f'assets/intro-{i+1}.png',duration=1,title=text,kind='intro'))
 for i,s in enumerate(json.loads((P/'source/image-prompts.json').read_text())):shots.append(dict(image=f'assets/season-{i+1:02}.png',plate=f'assets/title-{i+1:02}.png',duration=4,title=s['word']+' — '+s['title'],kind='world'))
 for i,n in enumerate([1,2,3,4,5,6,7,8]):shots.append(dict(image=f'assets/season-{n:02}.png',plate='assets/recap-a.png' if i<4 else 'assets/recap-b.png',duration=.625,title='കാലം മാറും.' if i<4 else 'ചോദ്യങ്ങൾ ശേഷിക്കും.',kind='recap'))
 shots.append(dict(image='assets/end-card.jpg',plate=None,duration=5,title='കഥാനേരം — ഉടൻ വരുന്നു. കൂടെ ചേരൂ.',kind='end'))
 start=0
 for i,s in enumerate(shots):s.update(index=i,start=start);start+=s['duration']
 assert start==45
 (P/'source/timeline.json').write_text(json.dumps(dict(width=W,height=H,fps=FPS,duration=start,shots=shots),ensure_ascii=False,indent=2)+'\n')
 captions=[s for s in shots if s['kind']!='recap']
 captions+= [dict(start=35,duration=2.5,title='കാലം മാറും.'),dict(start=37.5,duration=2.5,title='ചോദ്യങ്ങൾ ശേഷിക്കും.')];captions.sort(key=lambda x:x['start'])
 (P/'exports/titles-ml.srt').write_text('\n\n'.join(f'{i+1}\n{clock(s["start"])} --> {clock(s["start"]+s["duration"])}\n{s["title"]}' for i,s in enumerate(captions))+'\n')
 return shots
def renderclip(s):
 target=P/f'review/clip-{s["index"]:02}.mp4'
 if target.exists():return target
 n=round(s['duration']*FPS);idx=s['index']
 zoom=f"scale=1200:-1,zoompan=z='1.015+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps=24,setsar=1"
 args=['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_complex_threads','1','-i',str(P/s['image'])]
 if s['plate']:
  args+=['-i',str(P/s['plate'])]
  graph=f"[0:v]{zoom}[pic];[pic][1:v]overlay=0:'24*exp(-6*t)',format=yuv420p[v]"
 else:graph=f'[0:v]{zoom},fade=t=out:st=4.6:d=0.4,format=yuv420p[v]'
 args+=['-filter_complex',graph,'-map','[v]','-frames:v',str(n),'-c:v','libx264','-preset','fast','-crf','18','-threads','2',str(target)]
 subprocess.run(args,cwd=P,check=True);print(f'Clip {idx+1}/20 ready',flush=True);return target
def main():
 layouts();shots=plan()
 with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(renderclip,shots))
 (P/'review/concat.txt').write_text(''.join(f"file 'clip-{s['index']:02}.mp4'\n" for s in shots))
 music=next((P/'audio').glob('music-*.wav'))
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(P/'review/concat.txt'),'-i',str(music),'-map','0:v:0','-map','1:a:0','-c:v','copy','-af','atrim=0:45,loudnorm=I=-16:LRA=11:TP=-1.5,afade=t=in:d=0.3,afade=t=out:st=43.8:d=1.2','-c:a','aac','-ar','48000','-b:a','192k','-t','45','-movflags','+faststart',str(P/'exports/Kathaneram-series-trailer.mp4')],check=True)
 print('45-second trailer ready',flush=True)
if __name__=='__main__':main()
