from pathlib import Path
import json,subprocess,zipfile,hashlib
P=Path(__file__).resolve().parents[1];v=P/'exports/Kathaneram-series-trailer-narrated.mp4'
r=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(v)]));t=json.loads((P/'source/timeline-narrated.json').read_text());assert abs(float(r['format']['duration'])-t['duration'])<.06
subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(v),'-f','null','-'],check=True)
(P/'review/validation-narrated.json').write_text(json.dumps({'duration':float(r['format']['duration']),'full_decode':'passed','voice_source':'User supplied Generated Audio December 31, 2026 - 10_04AM.wav, copied unchanged','voice_speed':1,'voice_trimmed':False,'caption_timing':'Phrase estimates guided by waveform pauses; listening alignment review remains pending','audio_listening':'Unavailable; technical decoding and waveform checks used','sha256':hashlib.sha256(v.read_bytes()).hexdigest()},indent=2)+'\n')
p=P/'README.md';s=p.read_text();p.write_text('**Current narrated version:** [Watch with your supplied recording](exports/Kathaneram-series-trailer-narrated.mp4) · [Narration captions](exports/captions-narrated-ml.srt). The full 33.21-second recording is preserved at its original speed, with a short visual tail. Captions use estimated phrase boundaries guided by waveform pauses. Rebuild with `python3 trailers/series-launch/source/build_narrated_trailer.py`. The original music-only trailer below is retained for comparison.\n\n**Future workflow:** tagged script in chat first → user’s AI Studio recording → video and supporting visuals. No music-only first pass by default.\n\n'+s)
p=P/'REVIEW.html';s=p.read_text().replace('exports/Kathaneram-series-trailer.mp4','exports/Kathaneram-series-trailer-narrated.mp4').replace('45-second series trailer','Narrated series trailer').replace('No narrator is included in this version.','Your supplied recording is included at its original speed.').replace('source/AI_STUDIO_HANDOFF.md','source/AI_STUDIO_HANDOFF.md');p.write_text(s)
p=P/'source/AI_STUDIO_HANDOFF.md';s=p.read_text();p.write_text('**Recording received:** Your 33.21-second narration is now integrated in `../exports/Kathaneram-series-trailer-narrated.mp4`, at unchanged speed. The original recording is preserved in `../audio/recordings/`. The original script handoff follows as reference. Future video/visual production must wait for the user’s recording after the tagged script is sent in chat.\n\n'+s)
p=P.parents[1]/'README.md';s=p.read_text().replace('trailers/series-launch/exports/Kathaneram-series-trailer.mp4','trailers/series-launch/exports/Kathaneram-series-trailer-narrated.mp4').replace('Watch the 45-second Shorts teaser','Watch the narrated Shorts trailer').replace('Music-led local export; not published.','Includes the user’s supplied narration; not published.');p.write_text(s)
z=P/'Kathaneram-trailer-package.zip';tmp=P/'package.tmp'
with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as archive:
 for f in sorted(P.rglob('*')):
  if not f.is_file() or f in [z,tmp] or '__pycache__' in f.parts or f.suffix=='.dat':continue
  if f.parent==P/'review' and f.suffix in ['.mp4','.log']:continue
  archive.write(f,Path('Kathaneram-trailer')/f.relative_to(P))
tmp.replace(z)
print('Narrated trailer decoded, docs updated and package rebuilt.',flush=True)
