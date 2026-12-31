from pathlib import Path
from urllib.parse import unquote
import json,re,hashlib,datetime,struct,sys
from PIL import Image

root=Path(__file__).resolve().parents[1]
reg=json.loads((root/'characters/registry.json').read_text())
errors=[]
checks=[]
chars=reg['characters']
for field in ['id','slug','name']:
    values=[d[field] for d in chars]
    if len(values)!=len(set(values)): errors.append('Duplicate '+field)
checks.append(f'{len(chars)} unique character IDs, names and folders checked.')
required=['DESIGN.md','TURNAROUND.md','EXPRESSIONS.md','PROMPTS.md','BACKLOG.md']
for d in chars:
    folder=root/'characters'/d['slug']
    for f in required:
        p=folder/f
        if not p.is_file() or p.stat().st_size==0: errors.append(str(p)+' missing/empty')
    for p in d['review_sheet_files']:
        if not (root/p).is_file(): errors.append('Missing declared image: '+p)
    if d['approval']!='pending': errors.append('Unrequested approval state: '+d['id'])
checks.append('All five required Markdown files exist per subject; all approval states remain pending.')
manifest=json.loads((root/'archive/originals/MANIFEST.json').read_text())
for d in manifest['files']:
    for p in [root/d['file'],root/'archive/originals'/d['file']]:
        if hashlib.sha256(p.read_bytes()).hexdigest()!=d['sha256']: errors.append('Source hash changed: '+str(p))
checks.append(f'{len(manifest["files"])} original files and archive copies match preserved SHA-256 checksums.')
count=0
for season,expected in [(1,12),(2,8),(3,8),(4,17)]:
    folder=root/'seasons'/f'season-{season:02}'
    eps=sorted((folder/'episodes').glob('episode-*'))
    if len(eps)!=expected: errors.append(f'Season {season}: {len(eps)} episodes, expected {expected}')
    for ef in eps:
        count+=1
        for f in ['README.md','BACKLOG.md']:
            if not (ef/f).is_file(): errors.append(str(ef/f)+' missing')
checks.append(f'Four season folders and {count} ordered episode scope/backlog pairs checked.')
paths=[root/'README.md',root/'BACKLOG.md']+list((root/'characters').rglob('*.md'))+list((root/'seasons').rglob('*.md'))+list((root/'planning').glob('*.md'))
linkcount=0
for p in paths:
    for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text()):
        if target.startswith(('https:','http:','#','mailto:')): continue
        # Angle-bracket targets allow parentheses/spaces. Current generated links use slugs.
        target=unquote(target.strip('<>').split('#')[0])
        if not target: continue
        linkcount+=1
        if not (p.parent/target).exists(): errors.append(f'Broken local link {p.relative_to(root)} -> {target}')
checks.append(f'{linkcount} relative local Markdown links checked for existing destinations.')
rendered=[d for d in chars if d['review_sheet_files']]
assets=[]
for d in rendered:
    for rel in d['review_sheet_files']:
        p=root/rel
        raw=p.read_bytes()
        if raw[:8]!=b'\x89PNG\r\n\x1a\n':
            errors.append('Invalid PNG header: '+rel)
            continue
        width,height=struct.unpack('>II',raw[16:24])
        if min(width,height)<512:
            errors.append('Preview is only thumbnail-sized: '+rel)
        try:
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im:
                im.load()
                ranges=im.convert('RGB').getextrema()
                if not any(hi-lo>4 for lo,hi in ranges):
                    errors.append('Blank/uniform image detected: '+rel)
        except Exception as exc:
            errors.append('Image decoding failed: '+rel+' — '+str(exc))
        prompt=p.with_suffix('.prompt.txt')
        log=p.parent/'GENERATION_LOG.md'
        if not prompt.is_file() or not log.is_file(): errors.append('Missing generation provenance: '+rel)
        assets.append({'character_id':d['id'],'image':rel,'width':width,'height':height,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'prompt':str(prompt.relative_to(root)),'inspection_log':str(log.relative_to(root)),'tool':'built-in imagegen','status':'generated draft; user approval pending'})
(root/'characters/ASSETS.json').write_text(json.dumps(assets,ensure_ascii=False,indent=2)+'\n')
checks.append(f'{len(assets)} real PNG headers, dimensions, exact prompt files and inspection logs checked; asset checksums recorded.')
checks.append(f'{len(assets)} image files fully decoded and checked for readable pixel data and non-uniform content.')
checks.append(f'{len(rendered)} subjects have real review-sheet files; {len(chars)-len(rendered)} remain explicitly unrendered.')
if '--require-full' in sys.argv and len(rendered)!=154:
    errors.append(f'Full roster requested: expected 154 rendered subjects, found {len(rendered)}')
hashes=[a['sha256'] for a in assets]
if len(hashes)!=len(set(hashes)):
    errors.append('Duplicate image bytes found across review-sheet assets; inspect for copied placeholders')
checks.append(f'{len(set(hashes))} unique rendered-image SHA-256 values checked; no copied-image placeholders accepted.')
report=['# Library validation','', 'Run: '+datetime.datetime.now().astimezone().isoformat(timespec='seconds'),'', '**Result:** '+('FAIL' if errors else 'PASS'),'', *('- '+x for x in checks),'', '## Limits','', 'This is structural verification, not a claim of complete mythological research, image anatomy correctness, Malayalam language review or user approval. Episode pages are planning-only. Image inspection findings are in each previews/GENERATION_LOG.md. No audio, animation or video render is verified here.','']
if errors: report+=['## Errors','',*('- '+e for e in errors),'']
(root/'planning/VALIDATION.md').write_text('\n'.join(report))
print('\n'.join(checks))
if errors:
    print('\n'.join(errors[:40]))
    raise SystemExit(1)
