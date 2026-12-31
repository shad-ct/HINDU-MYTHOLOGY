"""Write the completed-delivery report only after all 154 real previews exist."""
from pathlib import Path
import datetime,json,subprocess,sys,re

ROOT=Path(__file__).resolve().parents[1]
reg=json.loads((ROOT/'characters/registry.json').read_text())
chars=reg['characters']
missing=[d['name'] for d in chars if not list((ROOT/'characters'/d['slug']/'previews').glob('review-sheet-v*.png'))]
if len(chars)!=154 or missing:
    raise SystemExit('Refusing completion report; missing previews: '+', '.join(missing))
subprocess.run([sys.executable,str(ROOT/'tools/render_records.py'),'refresh'],check=True,cwd=ROOT)
subprocess.run([sys.executable,str(ROOT/'tools/build_review_html.py')],check=True,cwd=ROOT)
subprocess.run([sys.executable,str(ROOT/'tools/validate_library.py'),'--require-full'],check=True,cwd=ROOT)
reg=json.loads((ROOT/'characters/registry.json').read_text())
chars=reg['characters']
events=[json.loads(x) for x in (ROOT/'planning/CHARACTER_RENDER_EVENTS.jsonl').read_text().splitlines() if x]
now=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
timeline=['# Full-roster render delivery','',f'Completed verification: {now}.','', '**154/154 current-roster subjects have actual generated review-sheet PNGs.** Eight previous sheets were preserved; 146 missing subjects were independently generated using built-in imagegen. There are no unrendered subject folders in the current roster.','', '[Offline gallery](../characters/REVIEW.html) · [Markdown gallery](../characters/REVIEW.md) · [Asset manifest](../characters/ASSETS.json) · [Validation](VALIDATION.md)','', 'Every folder includes its exact submitted prompt and generation log. Ensemble rows represent groups; mountain rows represent environment subjects. This closes base preview coverage, not every possible age, costume, prop, transformation, expression or camera angle. User approvals remain pending.','', '## Per-subject execution timeline','', 'Intervals below include provider queue, generation, tool delivery and saving. They are not measured human labour times. The initial eight sheets predate this correction run and have no newly invented start timestamps.','', '| ID | Subject | Start | Saved | Interval seconds |','| --- | --- | --- | --- | --- |']
for d in chars:
    preview_dir=ROOT/'characters'/d['slug']/'previews'
    old_error=preview_dir/'GENERATION_ERROR.json'
    if old_error.exists():
        previous=json.loads(old_error.read_text())
        history=preview_dir/'GENERATION_ERROR-resolved-v1.json'
        if not history.exists():
            previous.update({'resolved_at':now,'resolution':'A real review-sheet PNG was subsequently generated and passed full delivery verification.'})
            history.write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n')
            old_error.unlink()
    entries=[e for e in events if e['slug']==d['slug']]
    starts=[e for e in entries if e['event']=='started']
    saves=[e for e in entries if e['event']=='saved']
    if saves:
        save=saves[-1]
        start=next((e for e in reversed(starts) if e['time']<=save['time']),None)
        elapsed=round((datetime.datetime.fromisoformat(save['time'])-datetime.datetime.fromisoformat(start['time'])).total_seconds(),1) if start else None
        timeline.append(f'| {d["id"]} | {d["name"]} | {start["time"] if start else "Unrecorded"} | {save["time"]} | {elapsed if elapsed is not None else "Unmeasured"} |')
        note=f'''## Full-roster delivery verification — {now}

- Actual base-sheet preview: `{Path(d['review_sheet_files'][0]).name}` in previews. Later revisions, if present, have their own logs and saved timestamps.
- Generation started: {start['time'] if start else 'unrecorded'}.
- Saved to project: {save['time']}.
- Queue/generation/tool-delivery/save interval: {elapsed if elapsed is not None else 'unmeasured'} seconds; not human work duration.
- Tools: built-in imagegen; local Python record/index helpers; Pillow and SHA-256 for file verification.
- Reason: fulfil the explicit request for all 154 actual previews after the first eight were insufficient.
- Verification: image decoding, non-uniform content, provenance and unique image bytes checked in the full delivery validation.
- Remaining: detailed visual/continuity review, user approval, alternate states and scene-specific assets. See previews/GENERATION_LOG.md for observations.
'''
    else:
        timeline.append(f'| {d["id"]} | {d["name"]} | Prior batch; unmeasured | Prior batch; preserved | Unmeasured |')
        note=f'''## Full-roster delivery verification — {now}

Preserved the existing first-batch preview and exact prompt. Rechecked the actual image file during the 154-subject delivery validation. No new generation start time or user approval was invented. Original inspection notes remain in previews/GENERATION_LOG.md. Alternate states and any flagged visual corrections remain open.
'''
    bp=ROOT/'characters'/d['slug']/'BACKLOG.md'
    text=bp.read_text()
    text=re.sub(r'\n## Full-roster delivery verification —.*?(?=\n## |\Z)', '', text,flags=re.S)
    bp.write_text(text.rstrip()+'\n\n'+note)
timeline+=['','## Verification scope','', 'All saved review-sheet files were fully decoded, checked for non-uniform pixel content, assigned unique SHA-256 digests and linked to exact prompt files and generation logs. Coverage is 154/154 subjects; superseded image versions are retained separately. This proves saved render coverage and provenance; it is not a claim that every visual detail or generated label is textually accurate. Selected visual samples and known defects are documented in the individual logs.','', '## Remaining production work','', 'Review faces, iconography, species anatomy and costume continuity; correct any defects in versioned revisions; verify unsolicited age/name labels; generate required alternate states, additional right-side angles, prop details and scene assets. New episode scripts and final videos remain outside this character-render delivery.','']
(ROOT/'planning/CHARACTER_RENDER_DELIVERY.md').write_text('\n'.join(timeline))
rootback=ROOT/'BACKLOG.md'
text=rootback.read_text()
completion=f'''## Current delivery — {now}

**Base character preview coverage complete: 154/154 actual renders.** Preserved the original eight and generated the other 146 with built-in imagegen. All current subjects have a saved PNG, exact prompt and generation log. Full decoding, unique image checksums and local links passed validation. [Delivery timeline](planning/CHARACTER_RENDER_DELIVERY.md) records actual start/save events and limits. [Offline gallery](characters/REVIEW.html) and [Markdown gallery](characters/REVIEW.md) cover the full roster.

CHAR-003 is complete for base review sheets. CHAR-004 remains partial for detailed visual review; CHAR-005 user approval and CHAR-006 alternate states/extra views remain pending. No scripts, voice, animation or final videos were generated by this task. Earlier entries below are retained as chronological history and may describe earlier partial coverage.

'''
text=re.sub(r'\n## Current delivery —.*?(?=\n## )','',text,flags=re.S)
text=text.replace('# Series work log and backlog\n','# Series work log and backlog\n\n'+completion,1)
text=text.replace('| CHAR-003 | Render base character review sheets | In progress | Actual files only count; see gallery |','| CHAR-003 | Render base character review sheets | Complete: 154/154 | Actual PNGs, prompts and logs verified |')
text=re.sub(r'(?s)(## Status\n\n).*?(?=\n## )',lambda m:m[1]+'Base preview coverage is complete: all 154 current-roster subjects have actual generated sheets, exact prompts and generation logs. Image decoding, unique-file checks and local links passed verification. Character review, alternate states, additional views and episode production remain pending.\n',text,count=1)
rootback.write_text(text)
readme=ROOT/'README.md'
text=readme.read_text()
text=re.sub(r'\n\*\*Character render delivery:.*?\n','\n',text)
text=text.replace('# കഥാനേരം — Hindu mythology production library\n','# കഥാനേരം — Hindu mythology production library\n\n**Character render delivery: 154/154 subjects now have actual preview images.** [Open the complete offline gallery](characters/REVIEW.html) or [Markdown gallery](characters/REVIEW.md). Exact prompts and generation logs are saved beside each image.\n',1)
readme.write_text(text)
for season in range(1,5):
    cast=[d for d in chars if season in d['seasons']]
    bp=ROOT/'seasons'/f'season-{season:02}'/'BACKLOG.md'
    text=bp.read_text()
    text+=f'\n## Character render delivery — {now}\n\nAll {len(cast)} subjects in this season\'s planned source roster now have actual base review sheets in the shared character library. Individual approvals, required alternate states, episode-specific cast audit and scene production remain pending. Tools: built-in imagegen, local record/index helpers, image decoding and checksum validation. Shared characters reuse the same file rather than receiving a conflicting season-specific face.\n'
    bp.write_text(text)
print('Completed delivery report: 154/154 actual previews; per-character and per-season logs updated.')
