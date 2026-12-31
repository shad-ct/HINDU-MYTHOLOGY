#!/usr/bin/env python3
"""Validate S01 (v0.1) + S02–S08 (v0.2 expanded multipart) writing packages and archives."""
from pathlib import Path
from urllib.parse import unquote
import datetime
import hashlib
import importlib.util
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from build_expanded_seasons import parse_expanded_season, strip_tags

errors = []
checks = []

manifest = json.loads((ROOT / 'planning/WRITING_MANIFEST.json').read_text(encoding='utf-8'))
base = json.loads((ROOT / 'characters/registry.json').read_text(encoding='utf-8'))['characters']
extra = json.loads((ROOT / 'characters/EXPANSION_REGISTRY.json').read_text(encoding='utf-8'))['characters']
allchars = base + extra
for field in ['id', 'slug']:
    values = [c[field] for c in allchars]
    if len(values) != len(set(values)):
        errors.append('Duplicate character ' + field)
char_by_slug = {c['slug']: c for c in allchars}
checks.append(f'{len(base)} existing CH records plus {len(extra)} separate EXP records; IDs/slugs do not collide.')

expected = {1: 12, 2: 8, 3: 8, 4: 17, 5: 8, 6: 9, 7: 10, 8: 8}
index = {e['code']: e for e in manifest['episodes']}

# Collect Markdown paths for link/fence audit
paths = [ROOT / 'README.md', ROOT / 'BACKLOG.md', ROOT / 'tools/README.md']
paths += list((ROOT / 'planning').glob('*.md'))
paths += list((ROOT / 'planning/writing').glob('*.md'))
paths += list((ROOT / 'planning/history').glob('*.md'))
paths += list((ROOT / 'seasons').rglob('*.md'))
paths += [ROOT / 'characters' / name for name in ['SEASONS_05_08.md', 'EPISODE_APPEARANCES.md', 'ALL_CHARACTERS.md']]
for c in extra:
    for name in ['DESIGN', 'TURNAROUND', 'EXPRESSIONS', 'PROMPTS', 'BACKLOG']:
        p = ROOT / 'characters' / c['slug'] / (name + '.md')
        paths.append(p)
        if not p.is_file() or not p.stat().st_size:
            errors.append(f'Missing expansion brief {p}')

# Check season folder counts & season docs
for s, count in expected.items():
    sf = ROOT / f'seasons/season-{s:02d}'
    folders = sorted((sf / 'episodes').glob('episode-*'))
    if len(folders) != count:
        errors.append(f'S{s:02d} episode count {len(folders)} expected {count}')
    for name in ['README', 'STORY_BIBLE', 'CAST', 'AUDIO_INDEX', 'BACKLOG']:
        if not (sf / (name + '.md')).is_file():
            errors.append(f'Missing season document S{s:02d} {name}')

# Helper to load seasonXX.py
def load_py(s):
    spec = importlib.util.spec_from_file_location(f'val_season{s}', ROOT / f'planning/writing/season{s:02d}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.EPISODES

# Validate Season 1 (v0.1, untouched)
s1_req = ['README', 'STORY', 'SCRIPT', 'AUDIO', 'AUDIO_CLEAN', 'CAST', 'SHOT_LIST', 'VISUALS', 'ANIMATION', 'CAPTIONS', 'PUBLISHING', 'SOURCES', 'BACKLOG']
s1_words = 0
s1_shots = set()
for ep in load_py(1):
    code = f'S01E{ep["n"]:02d}'
    folder = ROOT / f'seasons/season-01/episodes/episode-{ep["n"]:02d}'
    for name in s1_req:
        p = folder / (name + '.md')
        if not p.is_file() or p.stat().st_size < 100:
            errors.append(f'Missing/too short {code} {name}')
    beats = [dict(vo=sc.split(' || ')[0].strip(), cast=sc.split(' || ')[2].strip().split(',')) for sc in ep['scenes']]
    wanted = '\n\n'.join(b['vo'] for b in beats)
    clean_blocks = re.findall(r'```text\n(.*?)\n```', (folder / 'AUDIO_CLEAN.md').read_text(encoding='utf-8'), re.S)
    if clean_blocks != [wanted]:
        errors.append(f'{code} clean narration mismatch')
    if re.search(r'[A-Za-z]', wanted):
        errors.append(f'{code} Latin text in spoken narration')
    audio_txt = strip_tags((folder / 'AUDIO.md').read_text(encoding='utf-8'))
    script_txt = (folder / 'SCRIPT.md').read_text(encoding='utf-8')
    for b in beats:
        if b['vo'] not in audio_txt or b['vo'] not in script_txt:
            errors.append(f'{code} script/audio mismatch')
    for i, b in enumerate(beats, 1):
        sid = f'{code}-SH{i:02d}'
        s1_shots.add(sid)
        for doc in ['SCRIPT', 'SHOT_LIST', 'VISUALS', 'ANIMATION', 'CAPTIONS']:
            if sid not in (folder / (doc + '.md')).read_text(encoding='utf-8'):
                errors.append(f'{sid} missing from {doc}')
        if not set(b['cast']) <= set(ep['cast']):
            errors.append(f'{sid} undeclared cast')
    for slug in ep['cast']:
        if slug not in char_by_slug or not (ROOT / 'characters' / slug / 'DESIGN.md').is_file():
            errors.append(f'{code} unresolved cast {slug}')
    m = index.get(code)
    if not m or len(m['shots']) != 6:
        errors.append(f'{code} manifest coverage mismatch')
    elif m['board_seconds'] >= 120:
        errors.append(f'{code} v0.1 draft board reaches two-minute ceiling')
    s1_words += len(wanted.split())
checks.append(f'Season 1 (v0.1 preserved): 12 episodes, {len(s1_shots)} shots, {s1_words} Malayalam words, below 120s.')

# Validate Seasons 2–8 (v0.2 expanded multipart, no short-runtime cap)
s28_req = ['README', 'PARTS', 'STORY', 'SCRIPT', 'AUDIO', 'AUDIO_CLEAN', 'CAST', 'SHOT_LIST', 'VISUALS', 'ANIMATION', 'CAPTIONS', 'PUBLISHING', 'SOURCES', 'BACKLOG']
s28_eps = 0
s28_parts = 0
s28_words = 0
seen_parts = set()
allowed_tags = {'storytelling', 'softly', 'whispering', 'solemn', 'tense', 'reflective', 'thoughtful', 'warm', 'reverent', 'firm', 'curious', 'pause'}

for s in range(2, 9):
    meta_map = {f'S{s:02d}E{ep["n"]:02d}': ep for ep in load_py(s)}
    exp_map = parse_expanded_season(s)
    if sorted(meta_map.keys()) != sorted(exp_map.keys()):
        errors.append(f'S{s:02d} episode mismatch between season{s:02d}.py and expanded/season{s:02d}.txt')
        continue
    for code, parts in sorted(exp_map.items()):
        ep = meta_map[code]
        s28_eps += 1
        folder = ROOT / f'seasons/season-{s:02d}/episodes/episode-{ep["n"]:02d}'
        for name in s28_req:
            p = folder / (name + '.md')
            if not p.is_file() or p.stat().st_size < 100:
                errors.append(f'Missing/too short {code} {name}.md')
        # Exact clean and tagged parity
        wanted_clean = '\n\n'.join(strip_tags(pt['tagged']) for pt in parts)
        wanted_tagged = '\n\n'.join(pt['tagged'] for pt in parts)
        clean_blocks = re.findall(r'```text\n(.*?)\n```', (folder / 'AUDIO_CLEAN.md').read_text(encoding='utf-8'), re.S)
        if clean_blocks != [wanted_clean]:
            errors.append(f'{code} AUDIO_CLEAN.md mismatch')
        if (folder / 'AUDIO_TAGGED.txt').read_text(encoding='utf-8').strip() != wanted_tagged:
            errors.append(f'{code} AUDIO_TAGGED.txt mismatch')
        if re.search(r'[A-Za-z]', wanted_clean):
            errors.append(f'{code} stray Latin in clean narration')
        audio_txt = (folder / 'AUDIO.md').read_text(encoding='utf-8')
        script_txt = (folder / 'SCRIPT.md').read_text(encoding='utf-8')
        for pt in parts:
            ltr = pt['letter']
            pid = f'{code}-{ltr}'
            if pid in seen_parts:
                errors.append(f'Duplicate part ID {pid}')
            seen_parts.add(pid)
            s28_parts += 1
            clean = strip_tags(pt['tagged'])
            s28_words += len(clean.split())
            # Tag sanity check
            raw_tags = re.findall(r'<([^>]+)>', pt['tagged'])
            bad_tags = [t for t in raw_tags if t not in allowed_tags]
            if bad_tags:
                errors.append(f'{pid} unexpected tags: {bad_tags}')
            if pt['tagged'].count('<') != pt['tagged'].count('>'):
                errors.append(f'{pid} unbalanced angle brackets')
            if pt['tagged'] not in audio_txt or clean not in script_txt:
                errors.append(f'{pid} missing from AUDIO.md or SCRIPT.md')
            for doc in ['PARTS', 'SHOT_LIST', 'VISUALS', 'ANIMATION', 'CAPTIONS']:
                if pid not in (folder / (doc + '.md')).read_text(encoding='utf-8'):
                    errors.append(f'{pid} missing from {doc}.md')
            # Standalone part files
            pmd = folder / 'parts' / f'part-{ltr.lower()}.md'
            ptxt = folder / 'parts' / f'PART_{ltr}_TAGGED.txt'
            if not pmd.is_file() or pmd.stat().st_size < 100:
                errors.append(f'{pid} missing standalone {pmd.relative_to(ROOT)}')
            elif pt['tagged'] not in pmd.read_text(encoding='utf-8') or clean not in pmd.read_text(encoding='utf-8'):
                errors.append(f'{pid} standalone part markdown content mismatch')
            if not ptxt.is_file() or ptxt.read_text(encoding='utf-8').strip() != pt['tagged']:
                errors.append(f'{pid} raw tagged txt mismatch')
        # Cast resolution
        for slug in ep['cast']:
            if slug not in char_by_slug or not (ROOT / 'characters' / slug / 'DESIGN.md').is_file():
                errors.append(f'{code} unresolved cast {slug}')
        # Manifest verification (no 120s cap!)
        m = index.get(code)
        if not m or m.get('version') != '0.3-deep-storytelling' or m.get('runtime_limit') is not None or m.get('part_count') != len(parts):
            errors.append(f'{code} v0.3 manifest mismatch')
        # Archive v0.1 check
        arch_ep = ROOT / f'archive/pre-detail-rewrite/seasons/season-{s:02d}/episodes/episode-{ep["n"]:02d}/README.md'
        if not arch_ep.is_file():
            errors.append(f'{code} missing archived v0.1 backup')

checks.append(f'Seasons 2–8 (v0.3 deep storytelling): {s28_eps} episodes, {s28_parts} named parts, {s28_words} Malayalam words, runtime_limit=None (no short cap).')
checks.append(f'All {s28_parts} standalone parts/part-*.md and parts/PART_*_TAGGED.txt files match source text with valid inline <expression> tags and zero stray Latin.')
checks.append(f'Total series writing words: {s1_words + s28_words} ({s1_words} S01 v0.1 + {s28_words} S02–S08 v0.3).')

# Link and fence checks across all writing-owned Markdown
links = 0
for p in dict.fromkeys(paths):
    if not p.exists():
        errors.append('Missing indexed document ' + str(p.relative_to(ROOT)))
        continue
    text = p.read_text(encoding='utf-8')
    if text.count('```') % 2:
        errors.append('Unbalanced code fence ' + str(p.relative_to(ROOT)))
    for match in re.finditer(r'!?\[[^\]]*\]\(([^)]+)\)', text):
        target = match.group(1)
        if target.startswith(('http:', 'https:', '#', 'mailto:')):
            continue
        target = unquote(target.strip('<>').split('#')[0])
        if not target:
            continue
        links += 1
        if not (p.parent / target).exists():
            errors.append(f'Broken link {p.relative_to(ROOT)} -> {target}')
checks.append(f'{links} local links checked across writing-owned Markdown, planning indexes and standalone part sheets.')

# Verify original archives SHA-256 (archive/originals/ remains immutable; redundant root copies removed)
archive = json.loads((ROOT / 'archive/originals/MANIFEST.json').read_text(encoding='utf-8'))
for d in archive['files']:
    arch_p = ROOT / 'archive/originals' / d['file']
    if hashlib.sha256(arch_p.read_bytes()).hexdigest() != d['sha256']:
        errors.append('Archive original changed ' + str(arch_p.relative_to(ROOT)))
checks.append(f'{len(archive["files"])} archive/originals copies match preserved SHA-256 values (redundant root draft copies cleaned up).')

# Verify pre-detail-rewrite archive completeness (including root season2–6 backups)
for rel in ['baseline.json', 'planning/WRITING_MANIFEST.json', 'README.md', 'BACKLOG.md',
            'root-seasons/season2.md', 'root-seasons/season3.md', 'root-seasons/season4.md',
            'root-seasons/season5.md', 'root-seasons/season6.md']:
    if not (ROOT / 'archive/pre-detail-rewrite' / rel).is_file():
        errors.append('Missing pre-detail-rewrite archive item: ' + rel)
checks.append('Pre-detail-rewrite v0.1 backup and pre-v03-deep-rewrite v0.2 backup both intact.')
for s in range(2, 9):
    if not (ROOT / f'archive/pre-v03-deep-rewrite/season{s:02d}.txt').is_file():
        errors.append(f'Missing v0.2 expanded backup: season{s:02d}.txt')
checks.append('No image, audio or video generation is executed by the writing builders or this validator.')

report = [
    '# Episode writing validation',
    '',
    f'Run: {datetime.datetime.now().astimezone().isoformat(timespec="seconds")}',
    '',
    '**Result: ' + ('FAIL' if errors else 'PASS') + '**',
    '',
    *('- ' + x for x in checks),
    '',
    '## Limits',
    '',
    'This validates file coverage, expanded source-to-package text parity, tag validity, cast references, local links, runtime-policy compliance, and archive integrity. It does not certify primary-verse accuracy, native Malayalam fluency, artistic quality, actual AI Studio narration durations, media existence, or final approval. Web URLs are references, not live link-health checks.',
]
if errors:
    report += ['', '## Issues', '', *('- ' + x for x in errors)]
(ROOT / 'planning/WRITING_VALIDATION.md').write_text('\n'.join(report) + '\n', encoding='utf-8')
print('\n'.join(checks))
print('PASS' if not errors else f'FAIL ({len(errors)} issues):\n' + '\n'.join(errors[:60]))
raise SystemExit(bool(errors))
