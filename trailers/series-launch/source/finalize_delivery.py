"""Check the trailer and assemble its complete local production package."""
from pathlib import Path
import json,subprocess,hashlib,zipfile,html
from PIL import Image
P=Path(__file__).resolve().parents[1]
video=P/'exports/Kathaneram-series-trailer.mp4'
r=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v=next(s for s in r['streams'] if s['codec_type']=='video');a=next(s for s in r['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],v['r_frame_rate'],v['nb_frames'])==(1080,1920,'24/1','1080')
assert float(r['format']['duration'])==45 and a['sample_rate']=='48000'
subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(video),'-f','null','-'],check=True)
board=Image.new('RGB',(1200,720),'#111a1c')
for i,t in enumerate([.5,4,8,12,16,20,24,28,32,36,39,42]):
 f=P/f'review/frame-{i:02}.jpg'
 subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(video),'-frames:v','1','-vf','scale=200:356',str(f)],check=True)
 board.paste(Image.open(f),(i%6*200,i//6*360))
board.save(P/'review/final-contact-sheet.jpg')
report={'runtime_seconds':45,'resolution':'1080x1920','fps':24,'video_frames':1080,'video_codec':v['codec_name'],'audio_codec':a['codec_name'],'audio_sample_rate':48000,'full_decode':'passed','visual_method':'Original generated stills with optical camera motion and designed title overlays','new_scene_images':8,'narration':'No narrator in current export; tagged AI Studio script supplied separately','audio_review':'Duration, decoding and waveform levels checked. Audio audition unavailable in this session.','release_status':'Local export only; not uploaded or scheduled','sha256':hashlib.sha256(video.read_bytes()).hexdigest()}
(P/'review/validation.json').write_text(json.dumps(report,indent=2)+'\n')
script=html.escape((P/'source/AUDIO_TAGGED.txt').read_text())
(P/'REVIEW.html').write_text('''<!doctype html><html lang="ml"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>കഥാനേരം — ട്രെയിലർ</title><style>body{margin:0;background:#111a1c;color:#eee5d6;font:17px/1.9 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:40px 24px}h1{font-size:44px}a{color:#c6a56a}.grid{display:grid;grid-template-columns:360px 1fr;gap:40px;margin:36px 0}video{width:100%;max-height:80vh}img{max-width:100%}pre{font:inherit;white-space:pre-wrap;background:#1c292a;padding:24px}small{color:#c6a56a}li{margin:8px 0}@media(max-width:720px){.grid{grid-template-columns:1fr}}</style><main><small>കഥകൾക്കപ്പുറം...</small><h1>കഥാനേരം</h1><div class="grid"><video controls playsinline preload="metadata" poster="exports/cover-portrait.jpg" src="exports/Kathaneram-series-trailer.mp4"></video><section><h2>45-second series trailer</h2><p>A music-led Malayalam teaser through eight story worlds. Original cinematic artwork, a faster closing montage and the series title reveal.</p><ul><li><a href="exports/Kathaneram-series-trailer.mp4">Download trailer MP4</a></li><li><a href="exports/cover-portrait.jpg">Portrait cover</a> / <a href="exports/thumbnail-landscape.jpg">Landscape thumbnail</a></li><li><a href="source/PUBLISHING.md">YouTube publishing copy</a></li><li><a href="source/AUDIO_TAGGED.txt">Expression-tagged Malayalam voice script</a></li><li><a href="source/AI_STUDIO_HANDOFF.md">AI Studio instructions</a></li><li><a href="exports/titles-ml.srt">On-screen title transcript</a></li><li><a href="README.md">Production notes and rebuilding</a></li></ul><small>No narrator is included in this version. Nothing has been uploaded or scheduled.</small></section></div><h2>Eight story worlds</h2><img src="review/artwork-board.jpg" alt="Eight original trailer images"><h2>Optional narration</h2><pre>'''+script+'''</pre></main></html>''')
archive=P/'Kathaneram-trailer-package.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for f in sorted(P.rglob('*')):
  if not f.is_file() or f==archive or '__pycache__' in f.parts or f.suffix=='.dat':continue
  if f.parent==P/'review' and (f.suffix in ['.mp4','.log'] or f.name.startswith('frame-')):continue
  z.write(f,Path('Kathaneram-trailer')/f.relative_to(P))
print(json.dumps(report,indent=2),flush=True)
