"""Validate and package the narrated delivery after render_narrated.py completes."""
from pathlib import Path
import subprocess,json,zipfile,hashlib
P=Path(__file__).resolve().parents[1]
video=P/'exports/S01E01-narrated.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
t=json.loads((P/'source/timeline-narrated.json').read_text())
assert abs(float(probe['format']['duration'])-t['duration'])<.06
v=next(s for s in probe['streams'] if s['codec_type']=='video')
a=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],a['sample_rate'])==(1080,1920,'48000')
subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(video),'-f','null','-'],check=True)
cues=json.loads((P/'source/captions-narrated.json').read_text())
assert all(c['end']>c['start']>=0 and c['end']<=t['duration'] for c in cues)
record={'video':video.name,'duration_seconds':float(probe['format']['duration']),'full_decode':'passed','width':1080,'height':1920,'fps':v['r_frame_rate'],'audio_sample_rate':48000,'timing_method':t['timing_method'],'speech_source':'User-provided recording, silence-trimmed and sped up 1.10x; no additional speech speed change','music':'Original existing score retimed to the new picture, mixed quietly with voice-driven ducking','listening_review':'Audio listening unavailable; waveform/decoding and automatic script/timing checks used','sha256':hashlib.sha256(video.read_bytes()).hexdigest()}
(P/'review/validation-narrated.json').write_text(json.dumps(record,indent=2)+'\n')
f=P/'REVIEW.html';s=f.read_text().replace('src="exports/S01E01-demo.mp4"','src="exports/S01E01-narrated.mp4"').replace('href="exports/S01E01-demo.mp4"','href="exports/S01E01-narrated.mp4"').replace('href="exports/captions-ml.srt"','href="exports/captions-ml-narrated.srt"').replace('60-second cinematic demo',f'{t["duration"]:.1f}-second narrated demo').replace('No narration has been generated. AI Studio recording is the next step.','Your supplied AI Studio narration is now included, using the trimmed, 10% faster edit.').replace('Caption timings are reading estimates. Retime them to the recorded voice.','Captions and scene changes now follow detected pauses and estimated sentence timing.');f.write_text(s)
f=P/'README.md';s=f.read_text();note=f'**Current narrated delivery:** [Watch the updated video](exports/S01E01-narrated.mp4) · [Retimed subtitles](exports/captions-ml-narrated.srt). Runtime {t["duration"]:.2f} seconds. Uses your provided AI Studio recording, with shortened silences and pitch-preserving 1.10× speed. Scene changes and captions follow detected pauses and estimated sentence timing; music is lowered and ducked under the voice. The original 60-second music-only demo is retained below for reference.\n\nRebuild the current delivery with `python3 demos/S01E01/source/render_narrated.py`. Saved timing data means no speech model is needed to rebuild. Details: `source/timeline-narrated.json`, `source/captions-narrated.json`, and `review/validation-narrated.json`.\n\n';f.write_text(s.replace('# Episode 1 demo — ഏകലവ്യൻ\n\n','# Episode 1 demo — ഏകലവ്യൻ\n\n'+note,1))
f=P/'source/AI_STUDIO_HANDOFF.md';s=f.read_text();f.write_text('**Recording received and integrated:** The current video is `../exports/S01E01-narrated.mp4`, using your edited recording. Its current retimed timeline and captions are in `timeline-narrated.json` and `captions-narrated.json`. The original 60-second handoff below is retained as reference.\n\n'+s)
f=P/'audio/edited/edit-report.json';s=json.loads(f.read_text());s['video_status']='Integrated in exports/S01E01-narrated.mp4; picture and captions retimed to edited narration';f.write_text(json.dumps(s,indent=2)+'\n')
root=P.parents[1];f=root/'README.md';s=f.read_text().replace('[Watch the Ekalavya demo](demos/S01E01/exports/S01E01-demo.mp4)','[Watch the narrated Ekalavya demo](demos/S01E01/exports/S01E01-narrated.mp4)').replace('A 60-second cinematic animatic with Malayalam captions and original music; narration remains ready for AI Studio recording.','The updated cinematic animatic includes the supplied AI Studio narration, edited pauses, 1.10× speech speed, retimed Malayalam captions and original music.');f.write_text(s)
archive=P/'S01E01-demo-package.zip';temp=P/'package.tmp'
with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for f in sorted(P.rglob('*')):
  if not f.is_file() or f in [archive,temp] or '__pycache__' in f.parts or f.suffix=='.dat':continue
  if f.parent==P/'review' and (f.suffix in ['.mp4','.log'] or f.name.startswith('encoded-frame-')):continue
  z.write(f,Path('S01E01')/f.relative_to(P))
temp.replace(archive)
print(json.dumps(record,indent=2),flush=True)
