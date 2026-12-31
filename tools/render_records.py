"""Persist built-in image-tool results and refresh indexes without rebuilding briefs."""
from pathlib import Path
import datetime,json,sys,shutil,hashlib,struct,re

ROOT=Path(__file__).resolve().parents[1]
def now(): return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def refresh():
    rp=ROOT/'characters/registry.json'
    reg=json.loads(rp.read_text())
    for d in reg['characters']:
        folder=ROOT/'characters'/d['slug']
        imgs=sorted((folder/'previews').glob('review-sheet-v*.png'))
        d['review_sheet_files']=[str(p.relative_to(ROOT)) for p in imgs]
        design=folder/'DESIGN.md'
        txt=design.read_text()
        preview=f'![{d["ml"]} — current generated draft](previews/{imgs[-1].name})' if imgs else 'No rendered preview yet. Generation is tracked in the series render backlog.'
        if len(imgs)>1:
            preview+='\n\nLatest version shown. Earlier images are retained in the asset inventory and generation history; use the latest version for review.'
        txt=re.sub(r'(## Preview\n\n).*?(\n## Asset inventory)',lambda m:m[1]+preview+'\n'+m[2],txt,flags=re.S)
        if imgs:
            links=', '.join(f'[{p.name}](previews/{p.name})' for p in imgs)
            txt=re.sub(r'^\| review-sheet \|.*$',f'| review-sheet | Generated draft; approval pending | {links} |',txt,flags=re.M)
        design.write_text(txt)
        backlog=folder/'BACKLOG.md'
        txt=backlog.read_text()
        if imgs:
            txt=re.sub(r'^\| Generate base review sheet \|.*$', '| Generate base review sheet | Generated draft | Actual image and prompt saved in previews |',txt,flags=re.M)
            txt=re.sub(r'^\| Inspect anatomy / continuity \|.*$', '| Inspect anatomy / continuity | Structural check complete; detailed visual review tracked separately | See previews/GENERATION_LOG.md |',txt,flags=re.M)
        backlog.write_text(txt)
    reg['asset_status_updated_at']=now()
    rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
    chars=reg['characters']
    have=sum(bool(d['review_sheet_files']) for d in chars)
    intro=['# കഥാപാത്രരൂപങ്ങൾ — full character gallery','',f'**Actual rendered coverage: {have}/{len(chars)} subjects.** Updated {now()}. All designs remain drafts; no user approvals inferred.','', '[Complete descriptions](README.md) · [Series backlog](../BACKLOG.md) · [Render progress](../planning/CHARACTER_RENDER_PROGRESS.md)','', 'Each individual has its own generated sheet. Ensembles have an ensemble sheet; mountains and other environments have subject studies rather than invented human faces. A sheet proposes a base identity and does not complete every alternate age, costume or transformation.','', 'Review format: **character → feature → desired change**. Existing eight sheets are preserved; the remaining roster is being rendered without another review gate.','']
    master=['# കഥാപാത്രങ്ങൾ — complete character library','',f'{len(chars)} unique subjects; {have} have actual review-sheet images. Designs are proposals, not approvals.','', '[Review gallery](REVIEW.md) · [Series](../README.md) · [Registry](registry.json) · [Render progress](../planning/CHARACTER_RENDER_PROGRESS.md)','']
    for d in chars:
        links=f'[Design]({d["slug"]}/DESIGN.md) · [Prompts]({d["slug"]}/PROMPTS.md) · [Backlog]({d["slug"]}/BACKLOG.md)'
        master += [f'## {d["id"]} — {d["ml"]}','',f'**{d["name"]}** · {d["type"]} · Seasons '+', '.join(map(str,d['seasons'])),'',d['design'],'',links,'']
        intro += [f'## {d["id"]} — {d["ml"]}','',f'**{d["name"]}** · '+links,'']
        if d['review_sheet_files']:
            image=f'![{d["ml"]}]({d["slug"]}/previews/{Path(d["review_sheet_files"][-1]).name})'
            master += [image,'']
            intro += [image,'']
        else:
            master += ['**Image pending.**','']
            intro += ['**Image pending.**','']
    (ROOT/'characters/README.md').write_text('\n'.join(master))
    (ROOT/'characters/REVIEW.md').write_text('\n'.join(intro))
    events=[]
    ep=ROOT/'planning/CHARACTER_RENDER_EVENTS.jsonl'
    if ep.exists():
        events=[json.loads(x) for x in ep.read_text().splitlines() if x]
    progress=['# Character render progress','',f'Updated: {now()}','',f'**{have}/{len(chars)} subjects have actual generated preview files; {len(chars)-have} remain.**','', 'Requested correction: render the entire 154-subject roster, not just written briefs or a small sample. Tool: built-in imagegen, one independent generation per subject. Exact prompts and results are saved per folder. No API/CLI fallback is used.','', '## Current coverage','', '| ID | Subject | Actual rendered image |','| --- | --- | --- |']
    for d in chars:
        link=f'[View](../{d["review_sheet_files"][-1]})' if d['review_sheet_files'] else 'Pending'
        progress.append(f'| {d["id"]} | {d["name"]} | {link} |')
    progress += ['','## Execution history','', '| Time | ID | Event |','| --- | --- | --- |']
    for e in events:
        progress.append(f'| {e["time"]} | {e.get("id",e.get("slug","—"))} | {e["event"]} |')
    progress += ['','Generated images have structural file checks; anatomy, iconographic accuracy and every expression require visual review. Passing a file check never sets approval. Existing known issues in the first eight sheets remain in their logs. Alternate states, opposite-side angles, extra emotions, props and final 9:16 scene assets remain separate work.','']
    (ROOT/'planning/CHARACTER_RENDER_PROGRESS.md').write_text('\n'.join(progress))
    return {'rendered':have,'total':len(chars),'remaining':len(chars)-have}

def event(payload):
    payload={'time':now(),**payload}
    with (ROOT/'planning/CHARACTER_RENDER_EVENTS.jsonl').open('a') as f:
        f.write(json.dumps(payload,ensure_ascii=False)+'\n')
    return payload

def record(payload):
    slug=payload['slug']
    if not re.fullmatch(r'[a-z0-9-]+',slug): raise ValueError('Invalid subject slug')
    folder=ROOT/'characters'/slug/'previews'
    folder.mkdir(exist_ok=True)
    stage=payload['event']
    if stage=='started':
        dest=folder/'review-sheet-v1.png'
        if dest.exists(): raise ValueError('Refusing to overwrite existing review sheet')
        (folder/'review-sheet-v1.prompt.txt').write_text(payload['prompt']+'\n')
    elif stage=='saved':
        src=Path(payload['source'])
        dest=folder/'review-sheet-v1.png'
        if dest.exists(): raise ValueError('Refusing to overwrite existing image')
        raw=src.read_bytes()
        if raw[:8]!=b'\x89PNG\r\n\x1a\n': raise ValueError('Tool output is not PNG')
        width,height=struct.unpack('>II',raw[16:24])
        shutil.copy2(src,dest)
        payload.update({'image':str(dest.relative_to(ROOT)),'width':width,'height':height,'sha256':hashlib.sha256(raw).hexdigest()})
        (folder/'review-sheet-v1.result.json').write_text(json.dumps({'recorded_at':now(),**payload},ensure_ascii=False,indent=2)+'\n')
        (folder/'GENERATION_LOG.md').write_text(f'''# {payload['name']} — executed generation

## review-sheet-v1

- Generated and saved: {now()}.
- Tool: built-in imagegen, one independent subject call; no CLI runner.
- Exact submitted prompt: review-sheet-v1.prompt.txt.
- Saved image: review-sheet-v1.png ({width} × {height}).
- Purpose: complete the full 154-subject character-preview roster requested by the user.
- Structural verification: valid PNG header, readable dimensions and recorded SHA-256; copied into the project from the tool's output path.
- Visual review: not yet claimed. Check subject, face, costume, attributes, anatomy, angle consistency and expression count against DESIGN.md and the exact prompt. The image may contain defects despite structural validity.
- Approval: pending user review. This base sheet does not imply that all age/costume/transformation variants exist.
- Timing: actual tool start/completion timestamps in the event log; elapsed time includes provider queue and generation, not measured human work.
''')
        with (folder.parent/'BACKLOG.md').open('a') as f:
            f.write(f'\n## Full-roster render entry — {now()}\n\nGenerated an actual individual preview using built-in imagegen; saved image, exact prompt, result metadata and checksum under previews. Reason: the user requested all 154 subjects, not only the first eight. Structural file checks passed; detailed visual review and approval remain pending.\n')
    elif stage=='failed':
        (folder/'GENERATION_ERROR.json').write_text(json.dumps({'recorded_at':now(),**payload},ensure_ascii=False,indent=2)+'\n')
    return event(payload)

if __name__=='__main__':
    if sys.argv[1]=='refresh': print(json.dumps(refresh()))
    elif sys.argv[1]=='record':
        # JSON arrives via stdin, never shell interpolation.
        print(json.dumps(record(json.load(sys.stdin)),ensure_ascii=False))
    elif sys.argv[1]=='queue':
        reg=json.loads((ROOT/'characters/registry.json').read_text())
        rows=[]
        for d in reg['characters']:
            if list((ROOT/'characters'/d['slug']/'previews').glob('review-sheet-v*.png')): continue
            prompt='''Use case: historical-scene. Asset: realistic cinematic Indian mythology CHARACTER REVIEW SHEET. Original character, no actor/TV likeness. Matte warm-grey studio backdrop, soft neutral light, natural skin pores/fur/scales, tactile handwoven cloth and restrained aged metal. Distinct individual facial identity, not the generic face of another male or female lead. No modern objects, European plate armour, caricature, plastic CGI skin, gore or watermark. Creative art interpretation, not a historical photograph. '''
            prompt+=f"SUBJECT: {d['name']}. DESIGN: {d['design']} "
            if d['type']=='ensemble':
                prompt+='COMPOSITION: ensemble identity contact sheet. Top: five different foreground members in full-body front view, with visibly different faces, ages within the stated range, physiques and garments, all fully clothed. Bottom: side/back views of two representative members and a selection of restrained expressions. Keep each member recognisable and label member numbers. For children use age-appropriate anatomy, no adult faces. No cloned population.'
            elif d['type']=='environment subject':
                prompt+='COMPOSITION: environment subject reference contact sheet with front, side, reverse and three-quarter mountain silhouettes, plus close rock/vegetation detail and calm/storm light studies. Geology and shape consistent; no human face or invented humanoid body. Ocean context only as needed to establish this subject. No human expression strip.'
            elif d['type']=='animal / serpent / bird':
                prompt+='COMPOSITION: four full-body species-accurate views across top (front, three-quarter, profile, back); below, eight separate posture/gaze studies for neutral, gentle joy, sorrow, anger, fear, surprise, determination and compassion, translated into natural animal behaviour rather than human lips/eyebrows. Keep wing/hood/tail/limb anatomy and markings stable. No human torso unless explicitly specified. Entire body, feet and wings/tail must fit the frame.'
            else:
                prompt+='COMPOSITION: landscape review contact sheet, four full-body views across top (front, three-quarter, side, back), eight face studies across bottom (neutral, joy, sorrow, anger, fear, surprise, determination, compassion). Same exact person, age, complexion, anatomy, hair, clothes and props in every view. Feet and head fully visible. Large readable faces. Keep any extra mythic anatomy deliberate, never accidental limbs. For Vanaras use credible muzzle/fur/tail anatomy and expressions.'
            # Multiple variants belong to later sheets, not a merged or inconsistent first render.
            overrides={
                'vishnu':'Use only the TWO-ARMED BRAHMACHARI STUDENT DISGUISE for this sheet: youthful Indian man, plain ochre cotton, staff and beads, natural brown skin, no crown, conch, discus, mace, lotus or extra arms. Same student state in every view.',
                'bhishma':'Use only the elderly commander state, long white beard and silver hair; no young man and no arrow-bed scene in this sheet.',
                'kunti':'Use only mature-mother state, no baby and no young-mother variant in this sheet.',
                'ashwatthama':'Use only pre-curse state, jewel present and no wound, same forehead state in every view.',
                'king-nala':'Use only royal King Nala state, not Bahuka disguise and not a Vanara.',
                'putana':'Use visitor disguise only: adult fully clothed woman, no infant, no nursing pose, no revealed giant body in this sheet.',
                'maricha':'Use humanlike mature rakshasa state only, no golden deer in this sheet.',
                'surasa':'Use humanlike adult naga-mother state only, no colossal serpent transformation in this sheet.',
                'ganga':'Use adult river-goddess state only, not royal disguise or water effects.',
                'indra':'Use celestial king state only, not either disguise.',
                'dyumatsena':'Use blind-forest-king state only, natural eyes and dignified posture, no grotesque white eyes.',
                'balarama':'Use adult state only, no child/youth variant.',
                'parvati':'Use adult ceremonial mountain-goddess state only, not tapas variant.',
                'dronacharya':'Use elderly teacher state only, no armoured commander variant.',
                'bali':'No unrequested alternate form.'
            }
            prompt+=' BASE STATE CONTROL: '+overrides.get(d['slug'],'Choose the principal neutral base state described above. Do not mix ages, transformation states or costumes between views.')
            prompt+=' Text: small English subject name and view/expression labels only; no large paragraphs. No other named character in this sheet. Respectful credible Indian visual world. Subject identity, material realism and consistent design matter more than decoration.'
            rows.append({**d,'prompt':prompt})
        (ROOT/'planning/CHARACTER_RENDER_QUEUE.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps(rows,ensure_ascii=False))
