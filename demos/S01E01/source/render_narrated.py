#!/usr/bin/env python3
"""Render the edited recorded narration with speech-timed scenes and captions.
Requires saved scene clips from build_demo.py, Pillow, and ffmpeg.
Speech timing JSON is saved, so rebuilding does not require a speech model.
"""
from pathlib import Path
import json,math,subprocess,re
import build_demo as base

P=Path(__file__).resolve().parents[1]
def main():
 t=json.loads((P/'source/timeline-narrated.json').read_text())
 cues=json.loads((P/'source/captions-narrated.json').read_text())
 d=t['duration']
 srt='\n\n'.join(f'{i+1}\n{base.clock(c["start"])} --> {base.clock(c["end"])}\n'+ '\n'.join(base.wrap(c['text'])) for i,c in enumerate(cues))+'\n'
 (P/'exports/captions-ml-narrated.srt').write_text(srt)
 header=(P/'source/captions-ml.ass').read_text().split('[Events]')[0]
 rows=['[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
 for c in cues:
  text='\\N'.join(base.wrap(c['text']))
  rows.append(f'Dialogue: 0,{base.clock(c["start"],True)},{base.clock(c["end"],True)},Default,,0,0,0,,{{\\fad(70,70)}}{text}')
 (P/'source/captions-narrated.ass').write_text(header+'\n'.join(rows)+'\n')
 args=['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_complex_threads','2']
 graphs=[]
 for i,s in enumerate(t['scenes']):
  args+=['-threads','1','-i',str(P/f'review/scene-{i+1:02}.mp4')]
  old=base.T['scenes'][i]['duration']
  graphs.append(f'[{i}:v]setpts={s["duration"]/old}*(PTS-STARTPTS),fps=24,tpad=stop_mode=clone:stop_duration=0.1,trim=duration={s["duration"]},setpts=PTS-STARTPTS[v{i}]')
 graphs.append(''.join(f'[v{i}]' for i in range(6))+'concat=n=6:v=1:a=0,ass=source/captions-narrated.ass,format=yuv420p[v]')
 args+=['-i',str(P/'audio/edited/S01E01-narration-edited.wav'),'-i',str(next((P/'audio').glob('music-*.wav')))]
 graphs+= [f'[6:a]apad,atrim=0:{d},loudnorm=I=-18:LRA=11:TP=-2,aresample=48000,asplit=2[voice][control]',f'[7:a]atempo={60/d},atrim=0:{d},loudnorm=I=-32:LRA=11:TP=-3,aresample=48000,afade=t=in:d=1,afade=t=out:st={d-3}:d=3[bed]','[bed][control]sidechaincompress=threshold=0.035:ratio=6:attack=20:release=300[ducked]','[voice][ducked]amix=inputs=2:normalize=0,alimiter=limit=0.95:level=0[a]']
 args+=['-filter_complex',';'.join(graphs),'-map','[v]','-map','[a]','-t',str(d),'-c:v','libx264','-preset','fast','-crf','19','-threads','4','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart',str(P/'exports/S01E01-narrated.mp4')]
 print(f'Rendering {d:.2f}s narrated episode',flush=True)
 subprocess.run(args,cwd=P,check=True)
 print('Narrated episode rendered',flush=True)
if __name__=='__main__':main()
