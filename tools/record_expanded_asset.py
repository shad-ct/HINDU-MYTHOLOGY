#!/usr/bin/env python3
"""Copy one generated still into an expanded episode and persist its prompt/state."""
import argparse,fcntl,hashlib,json,os,shutil
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];Q=R/'planning/SEASON2_IMAGE_QUEUE.json'
p=argparse.ArgumentParser();p.add_argument('id');p.add_argument('source');a=p.parse_args();source=Path(a.source)
assert source.is_file()
with (Q.with_suffix('.lock')).open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX);q=json.loads(Q.read_text());j=next(x for x in q['jobs'] if x['id']==a.id)
 dest=R/j['asset'];dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():assert dest.read_bytes()==source.read_bytes(),'Existing asset differs; create a new version'
 else:shutil.copy2(source,dest)
 with Image.open(dest) as im:im.verify()
 with Image.open(dest) as im:dimensions=list(im.size)
 j.update(status='generated' if abs(dimensions[0]/dimensions[1]-9/16)<.01 else 'aspect-review',generated_from=str(source),dimensions=dimensions,bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),review='pending visual review',tool='built-in image_gen')
 temporary=Q.with_suffix('.incoming.json');temporary.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');os.replace(temporary,Q)
 ep=R/j['folder'];(ep/'production/source/image-manifest.json').write_text(json.dumps([x for x in q['jobs'] if x['episode']==j['episode']],ensure_ascii=False,indent=2)+'\n')
 print(j['id'],j['status'],dimensions)
