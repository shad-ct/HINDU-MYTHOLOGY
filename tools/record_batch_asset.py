#!/usr/bin/env python3
"""Save one built-in-generated asset and update episode/batch records atomically."""
from pathlib import Path
import argparse,json,fcntl,shutil,os
from PIL import Image
R=Path(__file__).resolve().parents[1];S=R/'seasons/season-01';B=S/'BATCH_PRODUCTION_EP05-12.json'
p=argparse.ArgumentParser();p.add_argument('id');p.add_argument('generated_path');a=p.parse_args()
source=Path(a.generated_path).resolve();assert source.is_file()
with open(S/'.batch-production.lock','w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 batch=json.loads(B.read_text());job=next(x for x in batch['jobs'] if x['id']==a.id);ep=S/f'episodes/episode-{job["episode_number"]:02}'
 dest=ep/job['asset'];dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():
  assert dest.read_bytes()==source.read_bytes(),'Refusing to overwrite a different existing image'
 else:
  temp=dest.with_suffix('.incoming.png');shutil.copy2(source,temp);os.replace(temp,dest)
 with Image.open(dest) as im:im.verify()
 with Image.open(dest) as im:dimensions=list(im.size)
 job.update(status='generated',generated_from=str(source),dimensions=dimensions,size_bytes=dest.stat().st_size,review_state='awaiting visual QA')
 B.write_text(json.dumps(batch,ensure_ascii=False,indent=2)+'\n')
 local=[x for x in batch['jobs'] if x['episode_number']==job['episode_number']]
 (ep/'production/source/image-manifest.json').write_text(json.dumps(local,ensure_ascii=False,indent=2)+'\n')
 done=sum(x['status']=='generated' for x in local)
 tracker=f'# {job["episode"]} — production tracker\n\n- Images generated: {done} / {len(local)}\n- Visual QA: pending contact-sheet review\n- Ordered image usage: [IMAGE_SEQUENCE.md](IMAGE_SEQUENCE.md)\n- Source manifest: [production/source/image-manifest.json](production/source/image-manifest.json)\n'
 tracker+='- Supplied recording: 2_47PM WAV; final picture/captions being timed to this new recording.\n' if job['episode_number']==5 else '- Recording: awaiting user WAV. Silent preview will have provisional picture timing.\n- Recording script: [AUDIO_GENERATION.md](AUDIO_GENERATION.md)\n'
 (ep/'PRODUCTION_TRACKER.md').write_text(tracker)
print(f'{a.id}: saved ({done}/{len(local)} episode images)')
