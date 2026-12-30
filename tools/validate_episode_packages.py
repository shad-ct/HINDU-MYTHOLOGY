#!/usr/bin/env python3
"""Validate writing coverage and internal consistency, without rewriting render assets."""
from pathlib import Path
from urllib.parse import unquote
import datetime,hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from build_episode_packages import load_episodes
errors=[];checks=[]
manifest=json.loads((ROOT/'planning/WRITING_MANIFEST.json').read_text())
episodes=load_episodes()
base=json.loads((ROOT/'characters/registry.json').read_text())['characters']
extra=json.loads((ROOT/'characters/EXPANSION_REGISTRY.json').read_text())['characters']
allchars=base+extra
for field in ['id','slug']:
 values=[c[field] for c in allchars]
 if len(values)!=len(set(values)):errors.append('Duplicate character '+field)
char_by_slug={c['slug']:c for c in allchars}
expected={1:12,2:8,3:8,4:17,5:8,6:9,7:10,8:8}
required=['README','STORY','SCRIPT','AUDIO','AUDIO_CLEAN','CAST','SHOT_LIST','VISUALS','ANIMATION','CAPTIONS','PUBLISHING','SOURCES','BACKLOG']
paths=[ROOT/'README.md',ROOT/'BACKLOG.md',ROOT/'tools/README.md']
paths+=list((ROOT/'planning').glob('*.md'))+list((ROOT/'planning/writing').glob('*.md'))+list((ROOT/'planning/history').glob('*.md'))
paths+=list((ROOT/'seasons').rglob('*.md'))
paths+=[ROOT/'characters'/name for name in ['SEASONS_05_08.md','EPISODE_APPEARANCES.md','ALL_CHARACTERS.md']]
for c in extra:
 for name in ['DESIGN','TURNAROUND','EXPRESSIONS','PROMPTS','BACKLOG']:
  p=ROOT/'characters'/c['slug']/(name+'.md');paths.append(p)
  if not p.is_file() or not p.stat().st_size:errors.append(f'Missing expansion brief {p}')
checks.append(f'{len(base)} existing CH records plus {len(extra)} separate EXP records; IDs/slugs do not collide.')
index={e['code']:e for e in manifest['episodes']}
scene_ids=set();word_total=0
for s,count in expected.items():
 sf=ROOT/f'seasons/season-{s:02}'
 folders=sorted((sf/'episodes').glob('episode-*'))
 if len(folders)!=count:errors.append(f'S{s:02} episode count {len(folders)} expected {count}')
 for name in ['README','STORY_BIBLE','CAST','AUDIO_INDEX','BACKLOG']:
  if not (sf/(name+'.md')).is_file():errors.append(f'Missing season document S{s:02} {name}')
for e in episodes:
 folder=ROOT/f'seasons/season-{e["s"]:02}/episodes/episode-{e["n"]:02}'
 for name in required:
  p=folder/(name+'.md')
  if not p.is_file() or p.stat().st_size<100:errors.append(f'Missing/too short {e["code"]} {name}')
 clean=(folder/'AUDIO_CLEAN.md').read_text();blocks=re.findall(r'```text\n(.*?)\n```',clean,re.S)
 wanted='\n\n'.join(b['vo'] for b in e['beats'])
 if blocks!=[wanted]:errors.append(e['code']+' clean narration mismatch')
 if re.search('[A-Za-z]',wanted):errors.append(e['code']+' Latin text in spoken narration')
 audio=(folder/'AUDIO.md').read_text();script=(folder/'SCRIPT.md').read_text()
 for b in e['beats']:
  if b['vo'] not in audio or b['vo'] not in script:errors.append(e['code']+' script/audio mismatch')
 if audio.count('\n[')<6:errors.append(e['code']+' expression cues missing')
 for i,b in enumerate(e['beats'],1):
  sid=f'{e["code"]}-SH{i:02}'
  if sid in scene_ids:errors.append('Duplicate shot '+sid)
  scene_ids.add(sid)
  for doc in ['SCRIPT','SHOT_LIST','VISUALS','ANIMATION','CAPTIONS']:
   if sid not in (folder/(doc+'.md')).read_text():errors.append(f'{sid} missing from {doc}')
  if not set(b['cast'])<=set(e['cast']):errors.append(sid+' undeclared cast')
 for slug in e['cast']:
  if slug not in char_by_slug:errors.append(e['code']+' unresolved cast '+slug)
  if not (ROOT/'characters'/slug/'DESIGN.md').is_file():errors.append(e['code']+' missing character folder '+slug)
 m=index.get(e['code'])
 if not m or len(m['shots'])!=6:errors.append(e['code']+' manifest coverage mismatch')
 elif m['board_seconds']>=120:errors.append(e['code']+' draft board reaches two-minute ceiling')
 word_total+=len(wanted.split())
checks.append(f'All 8 seasons have expected episode counts: {", ".join(str(v) for v in expected.values())} = 80.')
checks.append('80 × 13 episode documents and 8 × 5 season documents exist and are nonempty.')
checks.append(f'{len(scene_ids)} unique shot IDs resolve across script, shot board, image/motion specifications and caption drafts.')
checks.append(f'80 expressive AUDIO sheets and 80 CLEAN blocks match the authored scripts exactly; {word_total} Malayalam narration words (whitespace heuristic).')
checks.append('All draft on-screen/optional casts resolve to declared character folders; provisional boards stay below 120 seconds.')
report_path=ROOT/'planning/WRITING_VALIDATION.md'
if not report_path.exists():report_path.write_text('# Episode writing validation\n\nValidation in progress.\n')
links=0
for p in dict.fromkeys(paths):
 if not p.exists():errors.append('Missing indexed document '+str(p.relative_to(ROOT)));continue
 text=p.read_text()
 if text.count('```')%2:errors.append('Unbalanced code fence '+str(p.relative_to(ROOT)))
 for match in re.finditer(r'!?\[[^\]]*\]\(([^)]+)\)',text):
  target=match.group(1)
  if target.startswith(('http:','https:','#','mailto:')):continue
  target=unquote(target.strip('<>').split('#')[0])
  if not target:continue
  links+=1
  if not (p.parent/target).exists():errors.append(f'Broken link {p.relative_to(ROOT)} -> {target}')
checks.append(f'{links} local links checked across writing-owned Markdown and planning indexes.')
archive=json.loads((ROOT/'archive/originals/MANIFEST.json').read_text())
for d in archive['files']:
 for p in [ROOT/d['file'],ROOT/'archive/originals'/d['file']]:
  if hashlib.sha256(p.read_bytes()).hexdigest()!=d['sha256']:errors.append('Original changed '+str(p.relative_to(ROOT)))
checks.append(f'{len(archive["files"])} original sources and their archive copies match preserved SHA-256 values.')
checks.append('No image, audio or video generation is executed by the writing builder or this validator.')
report=['# Episode writing validation','',f'Run: {datetime.datetime.now().astimezone().isoformat(timespec="seconds")}','', '**Result: '+('FAIL' if errors else 'PASS')+'**','', *('- '+x for x in checks),'','## Limits','','This validates file coverage, data/text consistency, cast references, links, draft time budgets and preservation. It does not certify source accuracy, native Malayalam fluency, artistic quality, actual narration duration, media existence or approval. Web URLs are references, not link-health claims. The original render workflow remains outside this validator. No final episode is certified production-ready.']
if errors:report+=['','## Issues','',*('- '+x for x in errors)]
(ROOT/'planning/WRITING_VALIDATION.md').write_text('\n'.join(report)+'\n')
print('\n'.join(checks));print('PASS' if not errors else '\n'.join(errors[:60]))
raise SystemExit(bool(errors))
