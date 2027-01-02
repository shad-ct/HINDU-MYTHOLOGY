#!/usr/bin/env python3
"""Reusable cinematic atmosphere/motion pass for an audio-timed episode folder.
Preserves base exports. Requires Pillow, numpy and FFmpeg/libass.
"""
from pathlib import Path
import argparse,json,subprocess,math,time,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFilter

FPS=24

def run(args,cwd):
 r=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],cwd=cwd,capture_output=True,text=True)
 if r.returncode:raise RuntimeError(r.stderr)

def atmosphere(P,T):
 D=T["duration"]
 active_start=T["scenes"][2]["start"]
 quiet_start=T["scenes"][-1]["start"]
 """Independent layers of wind-driven dust and soft moving daylight, no flames/stars."""
 dest=P/'review/effects/atmosphere.mp4'
 if dest.exists():return dest
 w,h=540,960;count=math.ceil(D*FPS)
 rng=np.random.default_rng(31403)
 particles=[(rng.uniform(0,w),rng.uniform(150,745),rng.uniform(5,20),rng.uniform(2,8),rng.uniform(.6,2.1),rng.uniform(.5,1)) for _ in range(42)]
 yy,xx=np.mgrid[0:h,0:w]
 # A feathered shaft of dusty daylight drifts separately from the picture.
 mask=((yy>100)&(yy<745)).astype(float)
 feather=np.minimum(np.clip((yy-100)/80,0,1),np.clip((745-yy)/110,0,1))
 args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-threads','2','-pix_fmt','yuv420p',str(dest)]
 proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
 for n in range(count):
  t=n/FPS
  strength=.45 if t>=quiet_start else (1.0 if active_start<t<quiet_start else .75)
  center=290+50*math.sin(t*.23)+.26*(yy-320)
  shaft=np.exp(-((xx-center)/125)**2)*feather*(3+2*math.sin(t*.35))*strength
  arr=np.stack([shaft,shaft*.76,shaft*.47],axis=-1).clip(0,255).astype('uint8')
  im=Image.fromarray(arr);d=ImageDraw.Draw(im)
  for x,y,vx,vy,r,bright in particles:
   px=(x+t*vx)%w;py=150+(y-150+t*vy+8*math.sin(t*.43+x))%595
   alpha=(.4+.6*math.sin(t*.8+x)**2)*bright*strength
   color=tuple(int(z*alpha) for z in (88,69,43))
   d.ellipse((px-r,py-r,px+r,py+r),fill=color)
  # Haze close to the ground, moving laterally; captions remain in a clean zone.
  for j in range(2):
   px=((t*(14+j*4)+j*280)%800)-130
   d.ellipse((px,640+j*25,px+250,700+j*25),fill=(int(7*strength),int(6*strength),int(4*strength)))
  im=im.filter(ImageFilter.GaussianBlur(.7))
  proc.stdin.write(im.tobytes())
 proc.stdin.close();err=proc.stderr.read().decode();code=proc.wait()
 if code:raise RuntimeError(err)
 print('Atmospheric motion layer ready',flush=True)
 return dest

def main():
 parser=argparse.ArgumentParser();parser.add_argument('episode_folder');args=parser.parse_args()
 P=Path(args.episode_folder).resolve();T=json.loads((P/'source/timeline.json').read_text());D=T['duration'];ID=T['scenes'][0]['id'].split('-')[0]
 folder=P/'review/effects';folder.mkdir(parents=True,exist_ok=True)
 exports=P/'exports';records=[];blend=.25
 # Distinct moves: push to the decision, pull back to reveal the formation, advance,
 # a controlled drift at the barrier, close in on the loss, recede from absence.
 moves=[(1.015,.065,.49,.51,.43),(1.10,-.075,.51,.48,.46),(1.025,.075,.48,.53,.45),(1.015,.065,.51,.56,.44),(1.02,.065,.47,.50,.43),(1.085,-.07,.50,.48,.46)]
 for i,s in enumerate(T['scenes']):
  frames=round((s['start']+s['duration'])*FPS)-round(s['start']*FPS)+(round(blend*FPS) if i<len(T['scenes'])-1 else 0)
  a,d,x0,x1,cy=moves[i%len(moves)];z=f'{a}+({d})*on/{frames-1}'
  x=f'(iw-iw/zoom)*({x0}+({x1-x0})*on/{frames-1})'
  y=f'(ih-ih/zoom)*{cy}'
  grade='eq=contrast=1.035:brightness=-0.004:saturation=0.94:gamma=1.01,colorbalance=rs=0.012:bs=-0.008:rh=0.018:bh=-0.012'
  if i==len(T['scenes'])-1:grade='eq=contrast=1.025:brightness=-0.005:saturation=0.88:gamma=1.01,colorbalance=rs=0.005:bs=0.012:rh=0.012'
  vf=f"scale=1200:2134:force_original_aspect_ratio=increase,crop=1200:2134,zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s=1080x1920:fps=24,setsar=1,{grade},vignette=angle=PI/5.5,format=yuv420p"
  target=folder/f'scene-{i+1:02}.mp4'
  if not target.exists():run(['-threads','1','-i',P/s['image'],'-vf',vf,'-frames:v',frames,'-c:v','libx264','-preset','veryfast','-crf','19','-threads','3',target],P)
  records.append({'scene':s['id'],'camera':{'zoom_start':a,'zoom_end':a+d,'horizontal_drift':[x0,x1]},'grade':grade,'transition_seconds':blend if i<len(T['scenes'])-1 else 0})
  print('Effects scene '+str(i+1)+f"/{len(T['scenes'])} ready",flush=True)
 atmosphere_file=atmosphere(P,T)
 picture=exports/f'{ID}-effects-picture-master.mp4'
 args=['-filter_complex_threads','2']
 for i in range(len(T['scenes'])):args+=['-threads','1','-i',folder/f'scene-{i+1:02}.mp4']
 args+=['-threads','1','-i',atmosphere_file,'-i',P/'assets/branding-overlay.png']
 graphs=[]
 for i in range(len(T['scenes'])):graphs.append(f'[{i}:v]settb=AVTB,setpts=PTS-STARTPTS,format=yuv420p[v{i}]')
 last='v0'
 for i in range(1,len(T['scenes'])):
  label=f'm{i}';graphs.append(f'[{last}][v{i}]xfade=transition=fade:duration={blend}:offset={T["scenes"][i]["start"]}[{label}]');last=label
 N=len(T['scenes'])
 graphs+=[f'[{last}]format=gbrp[base_rgb]',f'[{N}:v]scale=1080:1920,setsar=1,format=gbrp[atmo]','[base_rgb][atmo]blend=all_mode=screen:all_opacity=0.62[lit]',f'[lit][{N+1}:v]overlay=0:0,format=yuv420p[v]']
 if not picture.exists():run(args+['-filter_complex',';'.join(graphs),'-map','[v]','-t',D,'-c:v','libx264','-preset','veryfast','-crf','19','-threads','3',picture],P)
 print('Effects picture master ready',flush=True)
 effect=next((P/'audio/effects').glob('*.wav'))
 voice=P/T['audio'];mix=P/'audio'/f'{ID}-effects-mix.wav'
# DEPRECATED AUDIO BED (2027-01-01): Historical wind-only ambience bed.
# Do NOT reuse for S02E02+ episodes — use quiet, melodic background music (-34 to -36 LUFS
# pre-duck, EQ pocket around 2.2-3.0 kHz, sidechain ratio=6) per planning/POST_PRODUCTION_STANDARD.md.
 mixgraph=f'[0:a]apad,atrim=0:{D},aresample=48000,asplit=2[voice][key];[1:a]apad,atrim=0:{D},loudnorm=I=-31:LRA=9:TP=-9,aresample=48000,afade=t=in:d=0.8,afade=t=out:st={D-1}:d=1[bed];[bed][key]sidechaincompress=threshold=0.025:ratio=5:attack=12:release=400[duck];[voice][duck]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0:latency=1[a]'
 run(['-i',voice,'-i',effect,'-filter_complex_threads','2','-filter_complex',mixgraph,'-map','[a]','-t',D,'-ar','48000','-c:a','pcm_s16le',mix],P)
 for captions in [False,True]:
  name=f'{ID}-effects-captioned.mp4' if captions else f'{ID}-effects-clean.mp4'
  args=['-i',picture,'-i',mix,'-map','0:v:0','-map','1:a:0']
  args+=['-vf','ass=source/captions.ass','-c:v','libx264','-preset','veryfast','-crf','19','-threads','3'] if captions else ['-c:v','copy']
  run(args+['-t',D,'-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart',exports/name],P)
  print(name+' ready',flush=True)
 manifest={'profile':'battlefield','episode':ID,'duration':D,'scope':'Episode 3 and future episodes; previous releases unchanged','narration_processing':'Original timing and words retained; added ambience is ducked beneath narration; master peak limiter only','audio_effects_source':str(effect.relative_to(P)),'visual_effects':['varied camera pushes, pulls and lateral drift','independently animated dust particles and feathered light/haze','restrained warm grading, cooler desaturated aftermath','quarter-second dissolves and soft vignette'],'scenes':records,'sfx_mix':{'ambience_target_lufs':-31,'ducking_ratio':5,'limiter_ceiling_dbfs':-1.51},'implementation':'tools/build_episode_effects.py'}
 (P/'source/effects-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 print('Enhanced episode complete',flush=True)

if __name__=='__main__':main()
