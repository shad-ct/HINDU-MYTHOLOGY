#!/usr/bin/env python3
from pathlib import Path
import json,subprocess,shutil,math,re,hashlib,time
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
from PIL import Image,ImageDraw,ImageFont,ImageOps
R=Path(__file__).resolve().parents[1];S=R/'seasons/season-01'
FONT='/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf'
fonts=list(Path('/usr/share/fonts').rglob('NotoSansMalayalam-Regular.ttf'))
if fonts:FONT=str(fonts[0])
def ff(args):
 p=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*map(str,args)],capture_output=True)
 if p.returncode:raise RuntimeError(p.stderr.decode())
def overlay(P,ep,preview=False):
 im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im)
 font=ImageFont.truetype(FONT,27)
 d.text((62,70),f'S01E{ep:02}  |  മഹാഭാരത കഥകൾ',font=font,fill=(244,231,205,225),stroke_width=1,stroke_fill=(10,10,10,200))
 if preview:
  d.rounded_rectangle((60,1660,1020,1800),radius=16,fill=(12,18,23,200))
  d.text((95,1682),'ചിത്രകരട് • ശബ്ദം ചേർക്കാനുണ്ട്',font=ImageFont.truetype(FONT,34),fill=(245,237,218,255))
  d.text((95,1735),'PROVISIONAL PICTURE PREVIEW',font=font,fill=(204,196,179,255))
 if ep==12:d.text((62,125),'ഖാട്ടുശ്യാം ഭക്തിപാരമ്പര്യം',font=font,fill=(244,231,205,255),stroke_width=1,stroke_fill=(0,0,0,220))
 im.save(P/'assets/branding-overlay.png')
def prepare5():
 EP=S/'episodes/episode-05';P=EP/'production';T=json.loads((P/'source/timeline.json').read_text());overlay(P,5)
 old=(EP/'ep5-antigravity/source/captions-enhanced.ass').read_text();header=old.split('Dialogue:')[0]
 lines=[x.split(',',9)[9] for x in old.splitlines() if x.startswith('Dialogue:')]
 phrases=json.loads((P/'source/phrase-timing.json').read_text());assert len(lines)==len(phrases)
 def ass(t):
  c=round(t*100);return f'{c//360000}:{c//6000%60:02}:{c//100%60:02}.{c%100:02}'
 def srt(t):
  c=round(t*1000);return f'{c//3600000:02}:{c//60000%60:02}:{c//1000%60:02},{c%1000:03}'
 out=[];sr=[]
 for n,(p,txt) in enumerate(zip(phrases,lines),1):
  bare=re.sub(r'\{[^}]*\}','',txt).replace('\\N',' ')
  assert bare==p['text'],(bare,p['text'])
  out.append(f"Dialogue: 0,{ass(p['start'])},{ass(p['end'])},Default,,0,0,0,,{txt}")
  sr.append(f"{n}\n{srt(p['start'])} --> {srt(p['end'])}\n{bare}\n")
 (P/'source/captions.ass').write_text(header+'\n'.join(out)+'\n')
 (P/'exports/S01E05-malayalam.srt').write_text('\n'.join(sr))
 (P/'exports/S01E05-captions-timing-note.md').write_text('# Caption timing\n\nAcoustic alignment from the earlier local recording cue plan to the new 2_47PM WAV. Source narration is unchanged. These are phrase estimates; a listening pass is still needed for release-level synchronization.\n')
 cfg=json.loads((P/'source/sfx-cues.json').read_text());rate=48000;D=T['duration'];total=round(D*rate)
 def read(path):
  b=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-f','f32le','-ac','1','-ar',str(rate),'-']);return np.frombuffer(b,dtype='<f4').copy()
 # DEPRECATED AUDIO BED (2027-01-01): Historical S01E03 wind-only ambience bed.
 # Do NOT reuse for S02E02+ — use quiet melodic background music per planning/POST_PRODUCTION_STANDARD.md.
 wind=read(R/'demos/S01E03/audio/effects/music-61.8s-89e5a9534e38.wav')
 seg=[wind[round(a*rate):round(b*rate)] for a,b in cfg['ambience']['segments_used_sec']]
 bed=seg[0];cross=round(.7*rate)
 while len(bed)<total:
  a=seg[(len(bed)//max(1,len(seg[0])))%2];f=np.linspace(0,1,cross)
  bed=np.concatenate([bed[:-cross],bed[-cross:]*(1-f)+a[:cross]*f,a[cross:]])
 bed=bed[:total];bed=bed/(np.max(np.abs(bed))+1e-6)*.026
 t=np.arange(total)/rate;drop=T['scenes'][5]['start'];env=np.interp(t,[0,1,drop-1,drop,drop+2,D-1,D],[0,1,1,.15,.12,.1,0]);mix=bed*env
 pack=Path('/home/mrrobot/.codex/skills/sound-effects/sfx');lic=json.loads((pack/'manifest.json').read_text());credits=[];placed=[]
 for c in cfg['cues']:
  x=read(pack/c['file']);x=x[round(c.get('trim_start',0)*rate):round(c.get('trim_end',len(x)/rate)*rate)]
  if c.get('lowpass_hz'):x=sosfilt(butter(4,c['lowpass_hz'],fs=rate,output='sos'),x)
  x=x/(np.max(np.abs(x))+1e-6)*10**(c['gain_db']/20)
  fade=min(len(x),round(c.get('fade_out_sec',.16)*rate));x[-fade:]*=np.linspace(1,0,fade)
  anchor=round(c['anchor_sec']*rate);align=c['align_mode'];offset=0 if align=='onset' else (int(np.argmax(np.abs(x))) if align=='peak' else len(x))
  start=anchor-offset
  if start<0:x=x[-start:];start=0
  end=min(total,start+len(x))
  if end>start:mix[start:end]+=x[:end-start]
  entry=next(z for z in (lic['bundled']+lic['default_kit']) if z['file']==c['file']);assert entry['license'].startswith('CC0')
  entry=dict(entry);entry.setdefault('attribution',entry.get('credit',entry.get('creator','CC0 source')));entry.setdefault('license_url','https://creativecommons.org/publicdomain/zero/1.0/');credits.append(entry);placed.append(dict(c,placed_start=round(start/rate,3),placed_end=round(end/rate,3)))
 (P/'audio/effects').mkdir(exist_ok=True)
 wavfile.write(P/'audio/effects/S01E05-designed-effects.wav',rate,(np.clip(mix,-.95,.95)*32767).astype('int16'))
 cfg['placed_cues']=placed;cfg['ambience']['resolved_source']=str(R/'demos/S01E03/audio/effects/music-61.8s-89e5a9534e38.wav');cfg['credits']=list({x['file']:x for x in credits}.values());cfg['note']='Effects only; no music. Existing project ambience segments and bundled CC0 effects. Retimed to 2_47PM voice. Final renderer ducks effects below narration.'
 (P/'source/SFX_SOURCES.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n')
 (P/'source/SFX_CREDITS.md').write_text('# Sound sources\n\nExisting project-generated wind/cloth ambience, excluding its bow-snap segment. No music added.\n\n'+'\n'.join(f"- {c['file']}: {c['attribution']} — {c['source_url']} — {c['license']} ({c['license_url']})" for c in cfg['credits'])+'\n')
 print('E5 captions and effects prepared',flush=True)
def preview(ep,jobs):
 EP=S/f'episodes/episode-{ep:02}';P=EP/'production';ID=f'S01E{ep:02}';overlay(P,ep,True)
 # Ten seconds per still is a deliberate image review pace, not speech timing.
 scenes=[dict(id=j['id'],image=str(Path(j['asset']).relative_to('production')),start=i*10,duration=10,description=j['prompt']) for i,j in enumerate(jobs)]
 T=dict(episode=ID,width=1080,height=1920,fps=24,duration=60,audio=None,timing_status='provisional; replace with actual recording timing',scenes=scenes)
 (P/'source/timeline-preview.json').write_text(json.dumps(T,ensure_ascii=False,indent=2)+'\n')
 clips=[]
 for i,s in enumerate(scenes):
  target=P/f'review/preview-shot-{i+1:02}.mp4';clips.append(target)
  if target.exists():continue
  frames=240;a=1.015 if i%2==0 else 1.075;delta=.055 if i%2==0 else -.055
  z=f'{a}+({delta})*on/239';x='(iw-iw/zoom)*0.5';y='(ih-ih/zoom)*0.43'
  vf=f"scale=1200:2134:force_original_aspect_ratio=increase,crop=1200:2134,zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s=1080x1920:fps=24,setsar=1,format=yuv420p"
  ff(['-threads','1','-i',P/s['image'],'-vf',vf,'-frames:v',frames,'-an','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2',target])
  print(f'{ID} preview shot {i+1}/6',flush=True)
 listing=P/'source/preview-concat.txt';listing.write_text(''.join("file '"+str(x)+"'\n" for x in clips))
 output=P/f'exports/{ID}-silent-picture-preview.mp4'
 ff(['-filter_complex_threads','1','-f','concat','-safe','0','-i',listing,'-i',P/'assets/branding-overlay.png','-filter_complex','[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]','-map','[v]','-an','-t','60','-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-movflags','+faststart',output])
 print(f'{ID} silent preview ready',flush=True)
def contacts(ep,jobs):
 EP=S/f'episodes/episode-{ep:02}';P=EP/'production';thumbs=[]
 for j in jobs:
  im=Image.open(EP/j['asset']).convert('RGB');thumb=ImageOps.contain(im,(270,480));tile=Image.new('RGB',(290,530),(18,21,25));tile.paste(thumb,((290-thumb.width)//2,30));d=ImageDraw.Draw(tile);d.text((10,8),j['id'],fill='white');thumbs.append(tile)
 sheet=Image.new('RGB',(290*4,530*math.ceil(len(thumbs)/4)),(18,21,25))
 for i,im in enumerate(thumbs):sheet.paste(im,((i%4)*290,(i//4)*530))
 sheet.save(P/'review/image-contact-sheet.jpg',quality=92)
def usage(ep,jobs):
 EP=S/f'episodes/episode-{ep:02}';P=EP/'production';ID=f'S01E{ep:02}';is5=ep==5
 T=json.loads((P/'source'/('timeline.json' if is5 else 'timeline-preview.json')).read_text())
 rows=['| Order | Image | Start | Duration | Use / move |','| ---: | --- | ---: | ---: | --- |']
 for i,(j,s) in enumerate(zip(jobs,T['scenes'])):
  story=s.get('description','').replace('|','/')
  if not is5:story='See IMAGE_SEQUENCE.md for story purpose.'
  rows.append(f"| {i+1} | [{j['id']}]({j['asset']}) | {s['start']:.3f}s | {s['duration']:.3f}s | {story} / {'push' if i%2==0 else 'pull'} |")
 intro='Narrated cut uses the supplied 65.95-second 2_47PM WAV; phrases mapped acoustically from the earlier cue plan. Caption sync still needs a listening review.' if is5 else '**Silent provisional preview.** Six stills, ten seconds each, 60 seconds total. This is image review pacing, not final narration timing. Send the recorded WAV for the final captions, effects mix and picture timing.'
 export=f'production/exports/{ID}-effects-captioned.mp4' if is5 else f'production/exports/{ID}-silent-picture-preview.mp4'
 (EP/'VIDEO_USAGE.md').write_text(f'# {ID} — video usage\n\n{intro}\n\n[Video]({export}) · [Image contact sheet](production/review/image-contact-sheet.jpg)\n\n'+'\n'.join(rows)+'\n\nPreserve the numbered scene order and the registered character states. Keep originals unchanged. For final exports add captions from actual narration. Scene-specific effects must follow the action and remain below narration.\n')
 if is5:(EP/'IMAGE_SEQUENCE.md').write_text(f'# {ID} — image sequence\n\nEight scenes, timed to the new 2_47PM recording. Earlier exports and recording remain separate.\n\n'+'\n'.join(rows)+'\n\nNo on-screen attack or death; use grief, a disarmed teacher and the empty chariot.\n')
 (EP/'PRODUCTION_TRACKER.md').write_text(f'# {ID} — production tracker\n\n- Images generated: {len(jobs)}/{len(jobs)}\n- Render: complete; technical verification pending\n- Visual QA: contact sheet awaiting review\n- '+('Recording: supplied 2_47PM WAV, unchanged. Caption timing needs listening review.' if is5 else 'Recording: awaiting user WAV. This video is a silent picture preview.')+f'\n- [Image sequence](IMAGE_SEQUENCE.md)\n- [Video and timing notes](VIDEO_USAGE.md)\n- [Asset manifest](production/source/image-manifest.json)\n')
def provenance():
 batch=json.loads((S/'BATCH_PRODUCTION_EP05-12.json').read_text())
 for ep in range(5,13):
  jobs=[j for j in batch['jobs'] if j['episode_number']==ep];EP=S/f'episodes/episode-{ep:02}'
  parts=[f'# S01E{ep:02} — generation prompts and references','Generated with the built-in image tool. Identity sheets are anchors only, never panel layouts. Each output is one coherent scene.']
  for j in jobs:
   refs='\n'.join(f'- {x}' for x in j['references'])
   parts.extend([f"## {j['id']}",f"Output: `{j['asset']}`",refs,j['prompt'],'Additional generation constraints: full-bleed portrait 9:16, one primary story moment; no collage, panels, lettering, logos, graphic injury or extra limbs. Reserve lower quarter for later Malayalam captions. Mentions of transitions are editing notes, not multiple moments in one still. Preserve named identities, modest ancient South Asian clothing and character state.'])
   if ep==6:parts.append('No sleeping victims, impacts, corpses, child injuries, unborn anatomy or visible wounds; use lamps, absence and grief.')
   if ep==10:parts.append('Shikhandi is an adult male warrior. No body-reveal or sensationalized transformation.')
   if ep==11:parts.append('Young Devavrata has black hair and the same facial structure. Arrow-bed skin remains intact: no penetration, blood or exposed injury.')
   if ep==12:parts.append('Exactly three arrows. No severed head, sacrifice, self-injury or body parts. Devotional adaptation labelled in edit.')
  (EP/'production/source/IMAGE_PROMPTS.md').write_text('\n\n'.join(parts)+'\n')
def main():
 provenance();prepare5();done=set()
 while len(done)<8:
  batch=json.loads((S/'BATCH_PRODUCTION_EP05-12.json').read_text())
  for ep in range(5,13):
   if ep in done:continue
   jobs=[j for j in batch['jobs'] if j['episode_number']==ep]
   if not all(j['status']=='generated' and (S/f'episodes/episode-{ep:02}'/j['asset']).exists() for j in jobs):continue
   P=S/f'episodes/episode-{ep:02}/production';contacts(ep,jobs)
   if ep==5:
    dest=P/'exports/S01E05-effects-captioned.mp4'
    if not dest.exists():subprocess.run(['python3',str(R/'tools/build_episode_effects_batch.py'),str(P)],check=True)
   else:
    dest=P/f'exports/S01E{ep:02}-silent-picture-preview.mp4'
    if not dest.exists():preview(ep,jobs)
   usage(ep,jobs);done.add(ep);print(f'EPISODE {ep} COMPLETE',flush=True)
  if len(done)<8:time.sleep(15)
 print('ALL BATCH RENDERS COMPLETE',flush=True)
if __name__=='__main__':main()
