"""Refresh the local review galleries as the finite 146-image queue completes."""
from pathlib import Path
import json,time,subprocess,sys
root=Path(__file__).resolve().parents[1]
last=None
while True:
    p=root/'planning/CHARACTER_RENDER_EVENTS.jsonl'
    try:
        events=[json.loads(x) for x in p.read_text().splitlines() if x] if p.exists() else []
    except json.JSONDecodeError:
        time.sleep(2)
        continue
    saved={e['slug'] for e in events if e['event']=='saved'}
    failed={e['slug'] for e in events if e['event']=='failed'}-saved
    state=(len(saved),len(failed))
    if state!=last:
        subprocess.run([sys.executable,str(root/'tools/render_records.py'),'refresh'],check=True,cwd=root)
        subprocess.run([sys.executable,str(root/'tools/build_review_html.py')],check=True,cwd=root)
        print(f'New queue: {len(saved)} saved, {len(failed)} failed; overall {8+len(saved)}/154',flush=True)
        last=state
    if len(saved|failed)==146:
        break
    time.sleep(5)
