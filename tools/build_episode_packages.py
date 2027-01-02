#!/usr/bin/env python3
"""Render authored episode data into draft production Markdown; never generate media.

Owns seasons/, expansion-character documents, and planning/WRITING_* only.
Does not update the concurrently maintained main character registry or render logs.
"""
from pathlib import Path
import argparse, datetime, importlib.util, json, math, re
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'planning/writing'
NAMES = {1:'മഹാഭാരതം — യുദ്ധത്തിന് പിന്നിലെ കഥകൾ',2:'ശിവന്റെ അത്ഭുതകഥകൾ',3:'കൃഷ്ണകഥകൾ',4:'രാമായണം — കഥകളും തീരുമാനങ്ങളും',5:'ദേവീകഥകൾ',6:'ഗണേശനും കാർത്തികേയനും',7:'വിഷ്ണു — രൂപങ്ങളും രക്ഷാകഥകളും',8:'ഉപകഥകളും പ്രാദേശിക പാരമ്പര്യങ്ങളും'}
ARCS = {
1:'An anthology, not war chronology: exclusion and costly generosity → young warriors and war’s moral damage → exile wisdom and agency → vows, consequences and a labelled devotional finale.',
2:'Devotion before death → misuse of a boon → accepting cosmic danger → moderating a river → humility in combat → pride at Kailasa → repentance → the cost of deception. Stories are an anthology of different textual traditions.',
3:'Infant protection → pastoral rescue → communal shelter → departure → sustained longing → a later adult rescue mission → public conflict → private friendship. Mark infant, boy, adolescent, Mathura and Dwaraka states separately.',
4:'Recognition and marriage → exile and delegated rule → loss and hospitality → alliance and a disputed killing → ocean mission and discovery → war preparations → battle → Sita’s painful testimony → a qualified return and coronation.',
5:'Preserve the supplied eight-topic release order. Mahisha, Madhu-Kaitabha and the Shumbha-cycle topics are thematic excerpts, not a continuous timeline. E05–06 revisit earlier events of E04’s war. Sati and Parvati then shift to Shaiva sources.',
6:'Ganesha’s restored identity → wisdom in a family challenge → humility in hospitality → repair after ridicule → understanding before writing → Kartikeya’s nurturing origins → responsibility in battle → Tamil Surapadman tradition → a separately labelled Palani return to the family-race motif.',
7:'Preserving life and knowledge → supporting shared work → restoring earth → resisting coercion → generosity and power → help at the limit of strength → contested nectar → a child’s changed purpose → reconciliation → a carefully framed future narrative. This is not a universal Dashavatara list.',
8:'Upanishadic questioning → truth and access to learning → mythic sacrifice → difficult relationship and recognition → grief and overgeneralisation → stopping collective punishment → Kerala folklore and interpretation → Tamil devotion and care. Textual traditions and regional legends stay explicitly named.'}
MAHA='https://www.wisdomlib.org/hinduism/book/the-mahabharata-mohan'
SHIVA='https://www.wisdomlib.org/hinduism/book/shiva-purana-english'
RAMA='https://www.valmikiramayan.net/'
EXACT={
(1,1):[('Ekalavya passage, existing R03','https://www.wisdomlib.org/hinduism/book/the-mahabharata-mohan/d/doc4127.html','previous ledger check; re-audit before lock')],
(1,12):[('Rajasthan Tourism: Khatu Shyam tradition','https://www.tourism.rajasthan.gov.in/content/rajasthan-tourism/en/tourist-destinations/khatu-shyam-temple.html','page opened this session; supports devotional provenance, vow and offering, not every arrow mechanism')],
(2,1):[('Kalantaka/Markandeya iconographic study','https://www.wisdomlib.org/hinduism/book/tevaram-religion-and-philosophy/d/doc421147.html','search lead inspected; exact primary text remains open')],
(2,2):[('Bhagavata 10.88','https://vedabase.io/en/library/sb/10/88/','chapter opened; brahmachari version retained')],
(2,3):[('Bhagavata 8.7','https://vedabase.io/en/library/sb/8/7/','chapter opened; poison and blue-throat episode')],
(2,7):[('Shiva Purana 2.5.49','https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226190.html','chapter opened; repentance/gana outcome inspected')],
(2,8):[('Shiva Purana 2.5.23','https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226164.html','chapter opened; Vrinda deception and curse'),('Shiva Purana 2.5.24','https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226165.html','chapter opened; Shiva’s wheel and Jalandhara death')],
(4,1):[('Ahalya invisible state 1.48.33','https://srivalmikiramayana.com/en/1/48/33/','previous R05; new Bala frame fetch failed, do not claim new verse verification')],
(4,6):[('Aranya 74 frame','https://www.valmikiramayan.net/utf8/aranya/sarga74/aranya_74_frame.htm','opened but frames only; verse text not retrieved')],
(4,16):[('Yuddha 116 frame','https://www.valmikiramayan.net/utf8/yuddha/sarga116/yuddha_116_frame.htm','frames only; direct verse reading pending'),('Yuddha 118 frame','https://www.valmikiramayan.net/utf8/yuddha/sarga118/yuddha_118_frame.htm','frames only; direct verse reading pending')],
(6,5):[('Scholarly lead on the Ganesha scribe appendix','https://brill.com/downloadpdf/edcollbook-oa/title/57671.pdf','search excerpt inspected; not a complete manuscript comparison')],
(6,8):[('Tamil Kanda Puranam illustrated account 17','https://murugan.org/gallery/kanda_puranam/html/kp_17.htm','search excerpt inspected; peacock/rooster outcome; primary Tamil passage still pending')],
(7,9):[('Bhagavata 9.4','https://vedabase.io/en/library/sb/9/4/','chapter opened; full reconciliation continues in 9.5')],
(7,10):[('Bhagavata 12.2','https://vedabase.io/en/library/sb/12/2/','chapter opened; textual future narrative, no modern date endorsed')],
(8,1):[('Katha Upanishad archival translation lead','https://ignca.gov.in/Asi_data/14189.pdf','search excerpt inspected; three boons and inquiry, full passage pending')],
(8,2):[('Chandogya 4.4–4.9 reading lead','https://www.vedicsamhita.in/vedas/upanishads/chandogya/14?lang=en','search excerpt inspected; not copied into Malayalam')],
(8,7):[('Kerala Tourism: Rayiranellur legend','https://www.keralatourism.org/event/rayiranellur-hill-pilgrimage/122/','official search account inspected for rolling-stone motif and regional provenance')],
}
for n,ch in enumerate([6,16,25,39,47,59,74,81],1):
 EXACT[3,n]=[(f'Bhagavata 10.{ch}',f'https://vedabase.io/en/library/sb/10/{ch}/','chapter summary opened; relevant verse wording and adjacent chapters still to audit')]
for n in range(1,7):
 EXACT[5,n]=[('Devi Mahatmya chapter index','https://devimahatmya.com/book/','index/search mapping only; full selected chapter not verified')]
EXACT[5,3].append(('Raktabija, chapter 8','https://dhih.org/devi-mahatmya/chapter-8/','search excerpt inspected; no translation copied'))


def write(path,text):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(text.rstrip()+'\n',encoding='utf-8')
def load_episodes():
 out=[]
 for season in range(1,9):
  spec=importlib.util.spec_from_file_location(f'writing_season{season}',DATA/f'season{season:02}.py')
  module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  for episode in module.EPISODES:
   e=dict(episode,s=season,code=f'S{season:02}E{episode["n"]:02}')
   e['beats']=[]
   for line in e['scenes']:
    fields=[v.strip() for v in line.split(' || ')]
    assert len(fields)==4,(e['code'],line)
    vo,visual,cast,delivery=fields
    ids=cast.split(',')
    assert set(ids)<=set(e['cast']),(e['code'],ids)
    e['beats'].append(dict(vo=vo,visual=visual,cast=ids,delivery=delivery))
   assert len(e['beats'])==6
   out.append(e)
 assert len(out)==80
 return out

def cue(delivery):
 d=delivery.lower()
 if any(v in d for v in ['grief','solemn','sober','grave','sorrow']):return 'ഗൗരവത്തോടെ, ശബ്ദം അല്പം താഴ്ത്തി; വാക്യത്തിനുശേഷം ചെറിയ ഇടവേള.'
 if any(v in d for v in ['warm','tender','affection','gentle','relief']):return 'സ്നേഹത്തോടെ, സ്വാഭാവികമായ മൃദുസ്വരത്തിൽ; വികാരം അടക്കിപ്പിടിച്ച്.'
 if any(v in d for v in ['tension','urgent','action','sharp','energetic']):return 'ആകാംക്ഷയോടെ, വ്യക്തമായ ഉച്ചാരണത്തിൽ; വേഗം അമിതമായി കൂട്ടരുത്.'
 if any(v in d for v in ['awe','reverent','wonder','devotional']):return 'ആദരവോടെ, അത്ഭുതത്തിന്റെ ഭാവത്തിൽ; അമിത നാടകീയത ഒഴിവാക്കുക.'
 if any(v in d for v in ['question','curious','intrigue','puzzle']):return 'കൗതുകത്തോടെ; ചോദ്യത്തിന് ശേഷം അരനിമിഷം നിർത്തുക.'
 if any(v in d for v in ['firm','resolve','authority','purpose']):return 'ഉറച്ച ശബ്ദത്തിൽ, ശാന്തമായി; പ്രധാന വാക്കുകൾക്ക് മിതമായ ഊന്നൽ.'
 return 'ചിന്തയോടെ, വ്യക്തമായി; ആശയം പൂർത്തിയാകുമ്പോൾ ചെറിയ ഇടവേള.'

def expressive_line(delivery, text):
 """User's project format: inline English <expression> tags, Malayalam words intact."""
 d=delivery.lower()
 if any(w in d for w in ['grief','solemn','sober','grave','sorrow']): tag='solemn'
 elif any(w in d for w in ['reflective','question']): tag='reflective'
 elif any(w in d for w in ['unease','uneasy']): tag='uneasy'
 elif any(w in d for w in ['warm','tender','affection','gentle','relief']): tag='warm'
 elif any(w in d for w in ['awe','reverent','wonder','devotional']): tag='reverent'
 elif any(w in d for w in ['curious','intrigue','puzzle']): tag='curious'
 elif any(w in d for w in ['tension','urgent','action','sharp','energetic']): tag='tense'
 elif any(w in d for w in ['firm','resolve','authority','purpose']): tag='firm'
 else: tag='thoughtful'
 # Pauses sit within the spoken paragraph; tags are performance cues, not words.
 text=text.replace('. ', '. <pause> ').replace('? ', '? <pause> ')
 if 'low voice' in d: return '<'+tag+'> <softly> '+text
 return '<'+tag+'> '+text

def source_rows(e):
 rows=EXACT.get((e['s'],e['n']))
 if rows:return rows
 if e['s']==1:return [('Mahabharata reference index',MAHA,'index opened; episode-specific passage check pending')]
 if e['s']==2:return [('Shaiva textual reference index',SHIVA,'candidate locator; episode-specific passage check pending')]
 if e['s']==4:return [('Valmiki Ramayana portal',RAMA,'portal opened; passage-level audit pending')]
 if e['s'] in [5,6]:return [('Shaiva textual reference index',SHIVA,'candidate only; selected tradition/text must be resolved')]
 if e['s']==7:
  candidates={1:'8/24',2:'8/7',3:'3/13',4:'7/8',5:'8/20',6:'8/3',7:'8/9',8:'4/8'}
  loc=candidates[e['n']]
  return [(f'Bhagavata {loc.replace("/",".")}',f'https://vedabase.io/en/library/sb/{loc}/','chapter mapped from reference indexes; full passage not verified')]
 if e['s']==8 and e['n']==3:return [('Bhagavata Dadhichi/Vritra lead','https://vedabase.io/en/library/sb/6/10/','candidate chapter, not yet read')]
 if e['s']==8 and e['n']==4:return [('Bhagavata Sukanya/Chyavana lead','https://vedabase.io/en/library/sb/9/3/','candidate chapter, not yet read')]
 if e['s']==8 and e['n'] in [5,6]:return [('Mahabharata reference index',MAHA,'index opened; Adi Parva passage audit pending')]
 return [('Text/tradition selection queue','../../../../planning/WRITING_RESEARCH.md','exact primary source pending; no invented URL or citation')]

def sound(visual):
 v=visual.lower()
 if any(x in v for x in ['water','river','lake','ocean','sea','pool','shore']):return 'Quiet melodic music (flowing woodwind/pad, ducked under speech; no continuous wind/hiss bed) + optional soft water accent in pause.'
 if any(x in v for x in ['chariot','battle','army','warrior','bow','spear']):return 'Lowered tense melodic music (muted low strings/subtle pulse, ducked under speech; no continuous wind/hiss bed) + one crisp CC0 wood/metal accent in pause.'
 if any(x in v for x in ['palace','court','assembly','throne']):return 'Lowered warm orchestral/string bed (ducked under speech; no noise bed) + optional subtle footfall/bell in pause.'
 if any(x in v for x in ['forest','tree','grove','hermitage','hill']):return 'Quiet serene melodic music (soft flute/tanpura pad, ducked under speech; no filtered-noise breeze/leaf bed) + near-silence at the decision.'
 return 'Quiet melodic story-matched background music (ducked under speech; no white-noise ambience bed) + sparse CC0 one-shot SFX in pauses.'

def motion(visual):
 v=visual.lower()
 if any(x in v for x in ['water','ocean','lake','river']):return 'Slow surface ripples and cloth movement; camera makes a tiny stable push; main pose and scale stay fixed.'
 if any(x in v for x in ['speaks','listens','conversation','addresses','greets','petition']):return 'One small breathing movement and a subtle eye shift; shallow camera push toward the listening face; no lip sync required for voice-over.'
 if any(x in v for x in ['arrow','spear','releases','clash','leap','charge']):return 'Use separate before/after stills for the story action; animate only dust, cloth and a restrained camera drift within each still.'
 return 'Subtle breathing, drifting dust or lamp flicker and a slow camera push; keep face, limbs, costume and props stable.'

def create_expansion(episodes,base,stamp):
 records=[]
 for i,line in enumerate((DATA/'new_characters.tsv').read_text().splitlines(),1):
  slug,name,ml,design=line.split('|')
  assert slug not in base,slug
  appearances=[e for e in episodes if slug in e['cast']]
  states=list(dict.fromkeys(e['cast'][slug] for e in appearances))
  records.append(dict(id=f'EXP-{i:03}',slug=slug,name=name,ml=ml,design=design,seasons=sorted({e['s'] for e in appearances}),variants=states,approval='pending',review_sheet_files=[],episode_codes=[e['code'] for e in appearances],namespace='writing-expansion'))
 allchars={**base,**{r['slug']:r for r in records}}
 for e in episodes:
  assert set(e['cast'])<=set(allchars),(e['code'],set(e['cast'])-set(allchars))
 write(ROOT/'characters/EXPANSION_REGISTRY.json',json.dumps(dict(status='draft; no images generated; separate namespace avoids background registry conflicts',characters=records),ensure_ascii=False,indent=2))
 master=['# Additional story cast — Seasons 5–8 and cross-season support','',f'Written at {stamp}. These {len(records)} records extend the story inventory; they do not enlarge or reset the active 154-image render queue. EXP IDs deliberately remain separate from CH IDs until a reviewed registry merge.','', '[Series cast appearances](EPISODE_APPEARANCES.md) · [Existing character master](README.md)','', '| ID | Character | Proposed look | Seasons |','| --- | --- | --- | --- |']
 for c in records:
  folder=ROOT/'characters'/c['slug'];folder.mkdir(exist_ok=True)
  links=' · '.join(f'[{name}]({name}.md)' for name in ['DESIGN','TURNAROUND','EXPRESSIONS','PROMPTS','BACKLOG'])
  master.append(f'| {c["id"]} | [{c["ml"]} — {c["name"]}]({c["slug"]}/DESIGN.md) | {c["design"]} | {", ".join(map(str,c["seasons"]))} |')
  states='\n'.join(f'- {s}' for s in c['variants'])
  ap='\n'.join(f'- [{e["code"]}: {e["topic"]}](../../seasons/season-{e["s"]:02}/episodes/episode-{e["n"]:02}/CAST.md)' for e in episodes if c['slug'] in e['cast'])
  write(folder/'DESIGN.md',f'# {c["id"]} — {c["ml"]} / {c["name"]}\n\n{links}\n\n**Editorial design draft; no render, inspection or approval claimed.**\n\n## Individual look\n\n{c["design"]}\n\n## Episode states to build\n\n{states}\n\n## Proposed appearances, including optional/context roles\n\n{ap}\n\n## Continuity and provenance\n\nWritten design choices are creative proposals, not historical portraits. Check each episode’s SOURCES.md before locking iconography. Reference images: none generated by this writing task. Do not borrow an existing similar face merely to fill the missing asset. Ensemble records need distinct members, and deity-form relationships need deliberate design continuity.\n\nTrack new renders separately; do not mark approved from a prompt or an empty folder.')
  write(folder/'TURNAROUND.md',f'# {c["name"]} — angle and state plan\n\n{links}\n\nIdentity anchor: {c["design"]}\n\nBuild front, front three-quarter left/right, both profiles and back views for each required state. Add top/underside studies only where the form demands them (wings, serpent coils, fish/tortoise, multiarm mounts). Lock scale against one episode partner or prop. Never claim a single generated sheet validates hidden anatomy.\n\n## State-specific requirements\n\n{states}\n\nA humanised deity, animal form, infant and adult are distinct reference tasks. Keep eye shape, palette and motif continuity only where that relationship has been selected. Each view: neutral light, full silhouette, no text generated in frame. **All views pending rendering and inspection.**')
  write(folder/'EXPRESSIONS.md',f'# {c["name"]} — expressions and performance\n\n{links}\n\n{c["design"]}\n\n| Study | Face / body direction | Episode use |\n| --- | --- | --- |\n| Neutral | Relax jaw or natural species equivalent; stable eye geometry | Identity reference |\n| Attention | Small eye movement, forward listening posture | Question and recognition |\n| Resolve | Grounded stance, controlled gaze | Decision |\n| Concern | Softened brow, slight pause, no caricature | Danger or care |\n| Grief | Held breath and lowered gaze; no distorted face | Loss if the script requires it |\n| Relief | Release shoulders, subtle smile or species equivalent | Rescue |\n| Awe | Lift gaze, avoid stretched eyes | Divine encounter |\n| Anger | Firm focus, restrained jaw/stance | Only when narrative conduct supports it |\n\nFor nonhuman forms use anatomically credible head/ear/posture equivalents rather than human lips pasted onto a muzzle. Ensembles require individual expression assignments; no cloned crowd faces. Deities retain selected iconography. **These are study requests, no expression assets exist from this task.**')
  write(folder/'PROMPTS.md',f'# {c["name"]} — reference prompt pack\n\n{links}\n\n## Identity portrait\n\n```text\nCreate an original realistic cinematic reference for {c["name"]}. {c["design"]} Natural material texture and coherent anatomy appropriate to this form. Dignified South Asian mythic visual language, no actor likeness, no borrowed film costume. Neutral background, soft side light, readable face. Single subject unless this registry entry is explicitly an ensemble. No lettering, watermark or invented scripture.\n```\n\n## Turnaround extension\n\nUse the identity portrait only after inspection; preserve exact face and iconographic count. Make each requested angle a separate clean full-body reference. For ensembles, first assign distinct member references. Keep props on the same hand/side across views.\n\n## Episode states\n\n{states}\n\nRender these as separately versioned tasks. Expressions: use the eight studies in EXPRESSIONS.md. Motion test: four seconds of subtle breathing or anatomically appropriate stillness; fixed face, camera and appendage count; no transformation.\n\nGeneration, review and approval are pending; this file is a specification.')
  write(folder/'BACKLOG.md',f'# {c["id"]} — character writing backlog\n\nWritten at {stamp}. Tools: original design writing, local Python 3 and Markdown; media generation not run.\n\n| Task | State | Why / evidence |\n| --- | --- | --- |\n| Draft individual look | Written draft | DESIGN.md |\n| Map episode states and roles | Written draft | Linked episode CAST.md files; optional roles labelled |\n| Specify angles and emotion range | Written draft | TURNAROUND.md and EXPRESSIONS.md |\n| Validate selected tradition and iconography | Pending | Episode sources and native/tradition review |\n| Create actual references | Pending | Separate image task after render-queue coordination |\n| Inspect anatomy and cross-view identity | Pending | Requires actual images |\n| Record user feedback/approval | Pending | Never inferred from generation |\n\nNo work duration measured. Next action: verify the form and state required by the earliest on-screen appearance, then queue renders without disturbing the existing 154-subject process.')
 write(ROOT/'characters/SEASONS_05_08.md','\n'.join(master))
 return allchars

def episode_package(e,chars,stamp):
 s,n,code=e['s'],e['n'],e['code'];folder=ROOT/f'seasons/season-{s:02}/episodes/episode-{n:02}'
 files=['STORY','SCRIPT','AUDIO','AUDIO_CLEAN','CAST','SHOT_LIST','VISUALS','ANIMATION','CAPTIONS','PUBLISHING','SOURCES','BACKLOG']
 nav=' · '.join(f'[{f}]({f}.md)' for f in files)
 beats=e['beats'];counts=[len(b['vo'].split()) for b in beats];durations=[max(5,math.ceil(w*.5+.7)) for w in counts]
 total=sum(durations);words=sum(counts);clock=0
 for i,(b,dur) in enumerate(zip(beats,durations),1):b.update(id=f'{code}-SH{i:02}',start=clock,end=clock+dur,words=counts[i-1]);clock+=dur
 text='\n\n'.join(b['vo'] for b in beats)
 top=f'# {code} — {e["topic"]}\n\n**Status: editorial draft v0.1; source review, Malayalam performance review and all final media remain pending.**\n\n[Season](../../README.md) · [Series bible](../../../../planning/SERIES_BIBLE.md)\n\n{nav}\n'
 write(folder/'README.md',top+f'\n## Episode purpose\n\n{e["premise"]}\n\nWorld: {e["world"]}\n\nProposed video title: **{e["title"]}**\n\nSix authored scenes; {words} whitespace-separated Malayalam words; planning board {total} seconds at a provisional 120 words/minute plus pauses. This is not a measured audio runtime. The original 45–55 second aim is retained where practical; use up to 119 seconds when needed, or edit after listening.\n\n## Story and production status\n\nThe complete voice-over is in SCRIPT.md; AI Studio copy blocks are in AUDIO.md and AUDIO_CLEAN.md. CAST.md distinguishes on-screen shot assignments from optional/context roles. No thumbnail, episode image, animation, narration or music is asserted to exist.\n\n## Immediate research issue\n\n{e["risk"]}\n\n## Next action\n\nRead SOURCES.md, review the Malayalam aloud and resolve the issue above. Then map approved character/state references to SHOT_LIST.md before any pilot render. Writing can proceed alongside character review; production approval cannot be inferred from this draft.')
 story=[f'# {code} — story, world and continuity','',e['premise'],'','## Selected narrative basis','',e['source'],'','## World and geography','',e['world'],'','Camera language: portrait 9:16, eye-level human/deity encounters, restrained warm materials and readable faces. Vast mythic scale gets a separate establishing view before close emotion. Sets are proposed creative reconstructions, not archaeological evidence.','', '## Complete six-beat treatment','']
 for i,b in enumerate(beats,1):story += [f'### {i}. {b["id"]}', '',b['vo'],'',f'Staging: {b["visual"]}','']
 story += ['## Continuity audit','',e['risk'],'','The current episode reaches its own consequence before the next-story invitation. A teaser does not authorise an extra unplanned character render. Source changes and time jumps must remain explicit. Do not infer calendar chronology from release number.','', '## Editorial exclusions','', 'The short centres the six events above. Other biographical details, war subplots or theological interpretations remain outside this cut unless a later revision expands the runtime. Any optional role in CAST.md may be omitted without deleting the spoken contextual reference.']
 write(folder/'STORY.md','\n'.join(story))
 script=[f'# {code} — complete Malayalam voice-over','', '**One narrator, narration-led.** English cues are direction; all spoken lines below are Malayalam. Character quotations are paraphrased through narration, not represented as verbatim scripture.','',f'Provisional board length: {total}s. Native-language polish, pronunciation audition and measured TTS timing remain open.','']
 for b in beats:script += [f'## {b["id"]} · {b["start"]:02}–{b["end"]:02}s (estimate)','',f'Performance: {b["delivery"]}.','',f'മലയാളം ഭാവനിർദേശം: {cue(b["delivery"])}','',b['vo'],'']
 write(folder/'SCRIPT.md','\n'.join(script))
 audio=[f'# {code} — AI Studio audio copy sheet','', '**Written audio plan only. No audio generated or auditioned.** Use section 2 as the primary copy-ready script: Malayalam narration with inline English <expression> tags. Tags are performance cues and must not be spoken. See planning/AUDIO_EXPRESSION_STANDARD.md for the project convention. AUDIO_CLEAN.md is the untagged companion; tag interpretation depends on the selected voice tool.','', '## 1. Copy into the voice direction/instruction field','', '```text','സ്വാഭാവികമായ കേരള മലയാളത്തിൽ, മുതിർന്ന പൊതുപ്രേക്ഷകർക്കായി കഥ പറയുക. ശബ്ദം ഊഷ്മളവും വ്യക്തവുമായിരിക്കണം. ഒരേയൊരു കഥാകൃത്തിന്റെ ശബ്ദം തുടരുക. ആദരവും കൗതുകവും ആവശ്യമായിടത്ത് പ്രകടിപ്പിക്കുക; കഥാപാത്രങ്ങളെ കാർട്ടൂൺ ശബ്ദത്തിൽ അനുകരിക്കരുത്. നൽകിയ മലയാളം മാത്രം വായിക്കുക. തലക്കെട്ടുകളും <expression> ടാഗുകളിലുള്ള ഭാവനിർദേശങ്ങളും വായിക്കരുത്. പുതിയ വാക്കുകളോ സംഗീതമോ ചേർക്കരുത്. നഷ്ടവും വേദനയും പറയുമ്പോൾ ശബ്ദം താഴ്ത്തുക; നിർണായക തീരുമാനത്തിനുശേഷം ചെറിയ ഇടവേള നൽകുക. വേഗം കൂട്ടി കഥ ഒതുക്കരുത്.','```','', '## 2. Complete Malayalam narration with expression cues','', '```text']
 for b in beats:audio += [expressive_line(b['delivery'], b['vo']),'']
 audio += ['```','', '## 3. Clean copy and segment workflow','', '[Open AUDIO_CLEAN.md](AUDIO_CLEAN.md) for one narration-only block. For precise expression control, generate each of the six paragraphs separately, applying its cue in the direction field; retain the same selected voice/settings. Assemble without changing the word order. Keep a 0.3–0.6 second pause at a decision and a short breath before the final invitation. These pause ranges are proposals, not recorded timings.','', '## Pronunciation audition list','']
 for slug in e['cast']:audio += [f'- {chars[slug]["ml"]} — {chars[slug]["name"]}; test the name in the actual sentence, not in isolation.']
 audio += ['', '## Scene sound and delivery plan','', '| Shot | Narration delivery | Planned music / sparse SFX (no white-noise beds) |','| --- | --- | --- |']
 for b in beats:audio += [f'| {b["id"]} | {cue(b["delivery"])} | {sound(b["visual"])} |']
 audio += ['', '## Mix and validation','', 'Narration stays intelligible on a phone speaker; score each scene using the approved 4-track epic Mixkit library (`#21`, `#127`, `#587`, `#614` — labeled cues in `planning/MUSIC_LIBRARY.md`, `-35.0 LUFS` pre-duck, presence-carved EQ, strongly sidechain-ducked under speech — **no synthetic white/pink/brown-noise ambient beds, wind hiss, or rejected tracks `#184`/`#205`/`#525`**) plus sparse CC0 one-shot SFX in breath pauses per `planning/POST_PRODUCTION_STANDARD.md`. Never copy recognisable film, devotional-song or other protected melodies. Audition at normal volume and check consonants, clipped word endings, unwanted spoken cues and invented filler. Measure exported audio and revise the shot board once; do not claim estimated timecodes are final.', '', f'Word count: {words} (whitespace heuristic). Planning speech range: {math.ceil(words/140*60)}–{math.ceil(words/105*60)} seconds before expressive pauses. Actual voice/model/settings, recording date, measured duration and listening approval: **pending**.']
 write(folder/'AUDIO.md','\n'.join(audio))
 write(folder/'AUDIO_TAGGED.txt','\n\n'.join(expressive_line(b['delivery'], b['vo']) for b in beats))
 write(folder/'AUDIO_CLEAN.md',f'# {code} — narration only\n\nCopy only the block below into the spoken-text field. Direction is in AUDIO.md.\n\n```text\n{text}\n```')
 cast=[f'# {code} — episode casting and state manifest','', 'Shot assignment is authoritative for this draft. A contextual/optional cast entry is not automatically a required on-screen asset. Existing previews are proposals and may not match the required age/costume. No approvals inferred.','', '| ID | Character | Episode state | Assigned shots / role |','| --- | --- | --- | --- |']
 for slug,state in e['cast'].items():
  c=chars[slug];shotids=[b['id'] for b in beats if slug in b['cast']]
  cast += [f'| {c["id"]} | [{c["ml"]} / {c["name"]}](../../../../characters/{slug}/DESIGN.md) | {state} | {", ".join(shotids) or "Context/optional; no current shot"} |']
 cast += ['', '## Character-specific reference needs','']
 for slug,state in e['cast'].items():
  c=chars[slug];cast += [f'### {c["id"]} — {c["ml"]}','',c['design'],'',f'Required episode state: {state}.','',f'[Design](../../../../characters/{slug}/DESIGN.md) · [Angles](../../../../characters/{slug}/TURNAROUND.md) · [Expressions](../../../../characters/{slug}/EXPRESSIONS.md) · [Reference prompts](../../../../characters/{slug}/PROMPTS.md)','']
 cast += ['## Lock checklist','', '- Match the same ID, face and scale across shots and seasons.','- Resolve every adult/child, disguise, armour, wound, transformation or divine-form state before animation.','- Treat ensemble members as distinct people; group registry entries are not permission to clone one face.','- Add a new design record before featuring an unlisted named character in a revised shot.','- Check off-screen mentions against source notes; no unnecessary render required.','',e['risk']]
 write(folder/'CAST.md','\n'.join(cast))
 shots=[f'# {code} — six-scene shot board','',f'All timecodes provisional; total {total}s. Retime to approved narration. Each SH ID has matching SCRIPT, VISUALS and ANIMATION entries.','', '| Shot | Estimate | Scale / lens proposal | Cast IDs | Action and consequence |','| --- | --- | --- | --- | --- |']
 lenses=['Close / 65mm equivalent','Wide / 28mm equivalent','Medium / 40mm equivalent','Medium close / 50mm equivalent','Close reaction / 65mm equivalent','Closing wide / 35mm equivalent']
 for i,b in enumerate(beats):shots += [f'| {b["id"]} | {b["start"]}–{b["end"]}s | {lenses[i]} | {", ".join(chars[x]["id"] for x in b["cast"])} | {b["visual"]} |']
 shots += ['', '## Edit instructions','', 'Start the first narration over the opening image immediately. A narrative transformation, death or major battle action uses an intentional cut between separate approved stills. Do not ask a short loop to invent the missing event. Reserve the lower area for Malayalam captions and the right edge for platform UI; check a real phone preview before export. Keep geography and screen direction established in STORY.md.','', 'Output proposal: 1080×1920 portrait, 24 fps. This is a design choice, not a platform requirement. Use a clean master without platform watermarks. Number revised assets with the shot ID and version; no files are implied to exist.']
 write(folder/'SHOT_LIST.md','\n'.join(shots))
 visual=[f'# {code} — original episode image specifications','', '**All images below are planned, not generated.** Character review sheets are identity references only. Use approved state-specific references when available; otherwise mark generation blocked rather than improvise a different face.','', 'Series look: realistic cinematic South Asian mythic world, natural textured cloth, restrained gold, readable skin and eyes, adult/general audience, portrait 9:16. No actor likeness or copied television/film costume.','']
 ani=[f'# {code} — animation and economical loop plan','', '**No animation rendered.** These are image-to-video direction drafts tied to shot IDs. Keep speech as voice-over; no lip-sync dependencies. Each motion prompt assumes an inspected input still.','']
 for b in beats:
  identity=' '.join(f'{chars[x]["name"]}: {chars[x]["design"]} Episode state: {e["cast"][x]}.' for x in b['cast'])
  visual += [f'## {b["id"]} · proposed `{b["id"]}-v01.png`','',f'Narrative moment: {b["visual"]}','', '```text',f'Create one original portrait 9:16 cinematic still for {code}, shot {b["id"]}. World: {e["world"]} Exact moment: {b["visual"]} Identity/state anchors: {identity} Preserve scene geography and plausible anatomy for the selected mythic forms. Faces readable at phone size, controlled depth of field, physically coherent material and light. Do not add extra named figures, duplicated props, modern objects, text, logos, watermarks, gore or actor likenesses. Leave caption space low in the frame. This is creative staging, not a historical photograph.','```','', 'Check: identity, hands/feet or species anatomy, exact weapon count, age/state, modest clothing, props, background extras and scene safety. Do not approve from filename alone.','']
  ani += [f'## {b["id"]}','', '```text',f'Animate the approved still for {b["id"]} for four seconds. Scene: {b["visual"]} {motion(b["visual"])} Preserve all registered identities, forms and costumes. No new characters, extra limbs, text, sudden weapon copies, scale drift, talking mouths, camera spin or invented violent contact. Ease ambient motion back to the starting state where possible; otherwise provide a short settling hold for a dissolve.','```','',f'Assembly: use this shot beneath its own narration segment ({b["start"]}–{b["end"]}s, provisional). A four-second loop does not fill that segment by itself: use a still hold, a gentle crop change or an inspected repeated loop; avoid an obvious repeated attack. High-motion event alternative: separate before/after stills with a clean cut.','']
 ani += ['## One-loop economy option','',f'Use {code}-SH01 as a four-second ambient loop with narration and carefully changed crops, plus two static inserts for the decision and consequence from SH04–SH05. This reduces movement cost but retains the story outcome. Do not use a single unchanging loop to imply that unrendered transformations occurred. Choose this edit only after a phone-size readability pass.','', 'Quality gate: inspect first/middle/last frames, face identity, flicker, limb/weapon count, cloth continuity and loop seam. Every generated asset remains pending until it passes.']
 write(folder/'VISUALS.md','\n'.join(visual));write(folder/'ANIMATION.md','\n'.join(ani))
 cap=[f'# {code} — Malayalam caption draft','', 'These are text chunks in reading order, not timed subtitle files. After approved audio exists, align each chunk to actual speech. Maximum four whitespace-separated words per proposed screen; check Malayalam grapheme rendering and line breaks on a phone. Do not split a word to force layout.','']
 for b in beats:
  ws=b['vo'].split();cap += [f'## {b["id"]}','']
  for j in range(0,len(ws),4):cap += [f'- {" ".join(ws[j:j+4])}']
  cap += ['']
 cap += ['Use a legible Malayalam font with complete conjunct support, high contrast and a restrained shadow. Keep captions off faces and away from app controls. No SRT timestamps are fabricated.']
 write(folder/'CAPTIONS.md','\n'.join(cap))
 desc=f'{beats[0]["vo"]}\n\n{beats[4]["vo"]}\n\nകഥാനേരം — {NAMES[s]}. വിവിധ പാഠങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിവരങ്ങൾ മാറാം. ഈ അവതരണത്തിന്റെ പാഠാധാരവും വ്യത്യാസങ്ങളും നിർമ്മാണക്കുറിപ്പുകളിൽ രേഖപ്പെടുത്തിയിരിക്കുന്നു.'
 tags=f'#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #{re.sub(r"[^\u0D00-\u0D7Fa-zA-Z0-9]", "", e["topic"])}'
 pub=[f'# {code} — Malayalam publishing and cover draft','', '**Copy draft; no channel update or upload performed.**','', '## Primary video title','',e['title'],'', '## Alternate title','',f'{e["topic"]}: ഈ തീരുമാനത്തിന് പിന്നിലെ കഥ','', '## Copyable description','', '```text',desc,'```','', '## Hashtags','',tags,'', '## Pinned discussion prompt','',f'{e["topic"]} എന്ന കഥയിലെ ഏത് തീരുമാനമാണ് നിങ്ങളെ ഏറ്റവും ചിന്തിപ്പിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.','', '## Cover / thumbnail copy','',f'**{e["label"]}**','', '## Cover generation specification','', '```text',f'Create an original cinematic cover illustration, portrait 9:16 master with a crop-safe central composition for an optional 16:9 companion thumbnail. {e["cover"]} Match the registered faces and episode states from CAST.md. Realistic materials and readable emotion, controlled light, one clear visual question. No text generated inside the image, no logos, no gore, no film/actor likeness. Keep space for a short Malayalam headline to be added in layout.','```','', '## Layout and release checks','', 'Add the supplied Malayalam headline in a real Malayalam font after generation. Test a small phone preview and the alternative crop; do not cut heads, weapons or essential clues. Caption, thumbnail, title and description must describe the same selected version. Confirm the actual channel name/rights settings and final media before upload. Release dates and visibility remain unset.']
 write(folder/'PUBLISHING.md','\n'.join(pub))
 source=[f'# {code} — source decisions and unresolved claims','', '**Draft adaptation, not a verified edition or a historical claim.** No translation text has been copied into the original Malayalam narration.','', '## Narrative basis','',e['source'],'', '## References and actual checking level','', '| Reference | What was actually checked |','| --- | --- |']
 for title,url,status in source_rows(e):source += [f'| [{title}]({url}) | {status} |']
 if s in [1,3,4]:source += ['',f'Local user-supplied reference: [original Season {s} notes](../../../../archive/originals/season{s}.md). These are narrative leads, not independent verification.']
 elif s==2:source += ['', 'Local user-supplied reference: [02.md roadmap](../../../../archive/originals/02.md). The original season2.md is empty; this package is newly authored.']
 elif s==5:source += ['', 'The eight-topic release list is preserved from [Season 4’s future roadmap](../../../../archive/originals/season4.md). Full new scripts are editorial proposals.']
 else:source += ['', 'This episode selection is newly proposed under the user’s instruction to develop Seasons 5–8. It is not an already approved original episode list.']
 source += ['', '## Specific issue to resolve','',e['risk'],'', '## Claim and version checklist','', '- Locate the actual passage in a named edition, not just a contents page or search snippet.','- Verify relationships, boon/weapon conditions, form changes and event order used in the six scenes.','- Record any intentionally excluded subplot and distinguish popular/regional additions.','- Check paraphrased dialogue against meaning; do not label it a direct quote.','- Have a fluent Malayalam reviewer read aloud for idiom, name pronunciation and respectful tone.','- Resolve iconography only to the level needed for each on-screen state.','', '## Lock record','', 'Edition/version chosen: provisional above. Exact verses checked: see actual checking level, otherwise pending. Reviewer/date: pending. Approved script version: none. Researcher must update this record before production lock.']
 write(folder/'SOURCES.md','\n'.join(source))
 backlog=[f'# {code} — work log and production backlog','',f'Written package v0.1 recorded at {stamp}. No elapsed authoring duration measured.','', '| Task | Current state | Why / how / evidence |','| --- | --- | --- |',f'| Preserve or propose topic | Written | {e["topic"]}; position {n} in season {s} |','| Define story, world, consequence | Written draft | STORY.md; original editorial staging |','| Write complete Malayalam narration | Written draft | SCRIPT.md; six linked scenes, one narrator |','| Prepare AI Studio copy text and expressions | Written draft | AUDIO.md plus clean block in AUDIO_CLEAN.md |','| Map scene cast and states | Written draft | CAST.md; stable CH/EXP IDs and per-shot links |','| Specify stills, motion, cover and metadata | Written draft | VISUALS, ANIMATION, SHOT_LIST, CAPTIONS and PUBLISHING |','| Verify named source passages | Partial / pending | SOURCES.md states exactly what was opened; no inferred verification |','| Review Malayalam idiom and performance | Pending | Native read-through and name audition |','| Review existing identities; render missing states | Pending | Parallel character process; no new render triggered here |','| Audition and generate narration | Pending | User’s AI Studio workflow; record actual voice/settings and duration |','| Retime storyboard and captions | Pending | Depends on real narration, no fabricated timings |','| Generate and inspect episode stills/animation | Pending | Approved references plus prompts, anatomy/continuity pass |','| Assemble and quality-check final video | Pending | Phone readability, audio mix, source consistency |','| Approve and publish | Pending | No date, upload or approval inferred |','', '## Work and decision log','', '1. Latest user instruction opened writing in parallel with ongoing image generation; earlier character-first writing hold superseded.','2. Authored the six narrative beats and English production staging; preserved original episode order for Seasons 1–5 and proposed later lists visibly.','3. Generated linked Markdown from authored data using local Python 3; generation means document rendering only.','4. Sources were mapped with actual read/search/failed-fetch states; source-dependent revisions stay open.','5. Structural links, six-shot coverage, cast IDs and source archive integrity are checked in the writing validation report. This is not a claim of native-language or theological approval.','', '## Next action and dependency','',e['risk'],'', 'First resolve this source issue and the read-aloud review. Then select the earliest missing state reference, test narration and make a pilot. Do not book publication before pilot throughput is known.','', '## Tools and timeline','', 'Original writing; rg and filesystem reads for supplied drafts; web search/open for source leads; Python 3 for repeatable Markdown rendering and structural validation; Git for local checkpoints. No audio/image/video model called by this workflow. Estimates are relative planning only; elapsed work and future dates are not fabricated.']
 write(folder/'BACKLOG.md','\n'.join(backlog))
 return dict(code=code,season=s,episode=n,topic=e['topic'],words=words,board_seconds=total,status='editorial-draft',folder=str(folder.relative_to(ROOT)),cast=[chars[k]['id'] for k in e['cast']],shots=[dict(id=b['id'],cast=[chars[x]['id'] for x in b['cast']],start=b['start'],end=b['end']) for b in beats])

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--refresh',action='store_true',help='Explicitly replace documents owned by this builder; preserve manual edits first.')
 parser.add_argument('--allow-overwrite-v02',action='store_true',help='Explicitly allow overwriting v0.2 expanded Seasons 2–8 (normally use tools/build_expanded_seasons.py).')
 args=parser.parse_args()
 manifest_path=ROOT/'planning/WRITING_MANIFEST.json'
 if manifest_path.exists() and not args.refresh:raise SystemExit('Already built. Preserve manual edits, then pass --refresh explicitly.')
 if manifest_path.exists() and ('0.2-expanded' in manifest_path.read_text(encoding='utf-8') or '0.3-deep' in manifest_path.read_text(encoding='utf-8')) and not args.allow_overwrite_v02:
  raise SystemExit('Seasons 2–8 are upgraded to v0.3-deep-storytelling. Run tools/build_expanded_seasons.py instead (or pass --allow-overwrite-v02 to revert intentionally).')
 stamp=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
 episodes=load_episodes();base={c['slug']:c for c in json.loads((ROOT/'characters/registry.json').read_text())['characters']}
 chars=create_expansion(episodes,base,stamp);manifest=[]
 master=['# All-character master — eight-season writing library','',f'Written inventory snapshot: {stamp}. {len(chars)} identity records, including contextual/optional cast. Existing CH image links are a snapshot; consult REVIEW.md for live coverage. EXP records have no images generated by the writing task. Inclusion does not imply approval.','', '[Image gallery](REVIEW.md) · [Episode appearances](EPISODE_APPEARANCES.md) · [Expanded profiles](SEASONS_05_08.md)','', '| ID | Character | Proposed look | Image reference |','| --- | --- | --- | --- |']
 for c in chars.values():
  previews=' · '.join(f'[Saved sheet](../{x})' for x in c.get('review_sheet_files',[])) or 'Render pending; check live gallery for CH updates'
  master.append(f'| {c["id"]} | [{c["ml"]} — {c["name"]}]({c["slug"]}/DESIGN.md) | {c["design"]} | {previews} |')
 write(ROOT/'characters/ALL_CHARACTERS.md','\n'.join(master))
 for e in episodes:manifest.append(episode_package(e,chars,stamp))
 appearances=['# All-season episode character appearances','', 'This writing index covers all eight seasons without mutating the active image-render registry. **On-screen** means a draft shot assignment, not an approved asset. Optional/context entries remain separate in each CAST.md.','', '[Existing identities](README.md) · [Additional identities](SEASONS_05_08.md)','', '| Character ID | Name | Draft on-screen appearances | Context/optional only |','| --- | --- | --- | --- |']
 for slug,c in chars.items():
  ons=[];optional=[]
  for e in episodes:
   if slug in e['cast']:
    link=f'[{e["code"]}](../seasons/season-{e["s"]:02}/episodes/episode-{e["n"]:02}/CAST.md)'
    (ons if any(slug in b['cast'] for b in e['beats']) else optional).append(link)
  if ons or optional:appearances.append(f'| {c["id"]} | [{c["ml"]}]({slug}/DESIGN.md) | {" · ".join(ons) or "None in this cut"} | {" · ".join(optional) or "—"} |')
 write(ROOT/'characters/EPISODE_APPEARANCES.md','\n'.join(appearances))
 dashboard=['# Writing dashboard — eight seasons, 80 episodes','',f'Package render recorded at {stamp}. Status throughout: **written editorial drafts, not final production approval**. Each episode has twelve specialist documents plus its README.','', '[Series bible](SERIES_BIBLE.md) · [All-episode audio index](AUDIO_INDEX.md) · [Source queue](WRITING_RESEARCH.md) · [Character appearances](../characters/EPISODE_APPEARANCES.md)','', '| Season | Episode | Script | AI Studio audio | Cast | Sources |','| --- | --- | --- | --- | --- | --- |']
 audios=['# AI Studio copy index — all 80 episodes','', 'Open AUDIO for Malayalam delivery directions and the complete expressive narration. Open CLEAN for narration only. No audio is generated; timings remain estimates.','', '| Episode | Malayalam topic | Expression copy sheet | Narration only |','| --- | --- | --- | --- |']
 for s in range(1,9):
  selected=[e for e in episodes if e['s']==s];sf=ROOT/f'seasons/season-{s:02}';roster=sorted({k for e in selected for k in e['cast']})
  page=[f'# Season {s:02} — {NAMES[s]}','',f'**{len(selected)} complete written episode packages, editorial draft v0.1.** Source checking, native Malayalam review, asset approval, audio and video production remain open.','', '[Series bible](../../planning/SERIES_BIBLE.md) · [Backlog](BACKLOG.md) · [Story bible](STORY_BIBLE.md) · [Season cast](CAST.md) · [Audio index](AUDIO_INDEX.md)','', '## Narrative flow','',ARCS[s],'', '## Episode packages','', '| Episode | Topic | Main story / production choice | Script | Audio |','| --- | --- | --- | --- | --- |']
  season_audio=[f'# Season {s:02} — Malayalam audio copy index','', '| Episode | Expressive script and direction | Narration only |','| --- | --- | --- |']
  for e in selected:
   rel=f'episodes/episode-{e["n"]:02}';full=f'../seasons/season-{s:02}/episodes/episode-{e["n"]:02}'
   page += [f'| {e["code"]} | [{e["topic"]}]({rel}/README.md) | {e["premise"]} | [Script]({rel}/SCRIPT.md) | [Audio]({rel}/AUDIO.md) |']
   dashboard += [f'| {s:02} | [{e["code"]}: {e["topic"]}]({full}/README.md) | [Written draft]({full}/SCRIPT.md) | [Copy sheet]({full}/AUDIO.md) | [Mapped]({full}/CAST.md) | [Open review]({full}/SOURCES.md) |']
   audios += [f'| {e["code"]} | {e["topic"]} | [AUDIO]({full}/AUDIO.md) | [CLEAN]({full}/AUDIO_CLEAN.md) |']
   season_audio += [f'| {e["code"]}: {e["topic"]} | [AUDIO]({rel}/AUDIO.md) | [CLEAN]({rel}/AUDIO_CLEAN.md) |']
  page += ['', '## Character scope','',f'{len(roster)} cast records including optional/context mentions; [CAST.md](CAST.md) distinguishes exact episode roles. Reuse existing CH identities across seasons; added EXP identities are separately tracked without changing the background render queue.','', '## Release proposal','',f'At three releases/week, this season occupies about {math.ceil(len(selected)/3)} weeks. This is a scheduling proposal, not booked publication. Script/voice/source and media approvals must precede any launch. No exact dates selected.']
  write(sf/'README.md','\n'.join(page));write(sf/'AUDIO_INDEX.md','\n'.join(season_audio))
  seasoncast=[f'# Season {s:02} — full cast and episode states','', '| ID | Character | Episodes and states |','| --- | --- | --- |']
  for k in roster:
   c=chars[k];uses=' · '.join(f'[{e["code"]}](episodes/episode-{e["n"]:02}/CAST.md): {e["cast"][k]}' for e in selected if k in e['cast'])
   seasoncast += [f'| {c["id"]} | [{c["ml"]} / {c["name"]}](../../characters/{k}/DESIGN.md) | {uses} |']
  write(sf/'CAST.md','\n'.join(seasoncast))
  bible=[f'# Season {s:02} — narrative and production bible','',ARCS[s],'', '## Episode-by-episode purpose and continuity','']
  for e in selected:bible += [f'### [{e["code"]} — {e["topic"]}](episodes/episode-{e["n"]:02}/STORY.md)','',e['premise'],'',f'World: {e["world"]}','',f'Research/continuity issue: {e["risk"]}','']
  bible += ['## Production identity','', 'One warm Malayalam narrator; English staging instructions; realistic cinematic portrait imagery; quiet ducked melodic background music (no white-noise ambient beds) + sparse CC0 one-shot SFX per `planning/POST_PRODUCTION_STANDARD.md`. Resolve each scene’s faces, age, form and props before motion. All narration and scene imagery in this bible are proposals until reviewed.','', '## Source method','', 'Episode SOURCES.md files carry actual retrieval states. Opening an index is not verification of every chapter. Newly authored scenes, camera positions and original paraphrases must remain distinguishable from textual assertions.']
  write(sf/'STORY_BIBLE.md','\n'.join(bible))
  previous=sf/'BACKLOG.md'
  if s<=4 and previous.exists() and not (sf/'BACKLOG_PRE_WRITING.md').exists():write(sf/'BACKLOG_PRE_WRITING.md',previous.read_text())
  write(sf/'BACKLOG.md',f'# Season {s:02} — work log and backlog\n\nWritten package checkpoint: {stamp}.\n\n| Task | State | Evidence / dependency |\n| --- | --- | --- |\n| Episode ordering | Preserved for S01–S05; proposed for S06–S08 | README.md |\n| Narrative flow and worlds | Written draft | STORY_BIBLE.md |\n| All {len(selected)} episode scripts | Written draft | Per-episode SCRIPT.md, not approved |\n| Malayalam audio text and expressions | Written draft | AUDIO_INDEX.md, per-episode AUDIO.md and AUDIO_CLEAN.md |\n| Cast and state mapping | Written draft | CAST.md and all-series appearances |\n| Image/motion/thumbnail directions | Written draft | Per-episode production files |\n| Exact source passage checks | Open | Every SOURCES.md; no finalisation |\n| Malayalam read-aloud and voice choice | Open | Native review, real AI Studio audition |\n| Required character states and images | Open | Background image process plus explicit added-state queue |\n| Final episodes and publication | Open | Pilot, measured audio, media QA and approval |\n\n## Why and how\n\nThe user explicitly requested complete writing while images continue, then expanded scope to all eight roadmap seasons. This supersedes the old writing hold. Authored scene data is rendered by Python 3 into linked Markdown, with no media calls. Git records the writing change separately from concurrent render changes.\n\n## Next work and timing\n\nResolve source questions in release order, perform Malayalam read-through, audition a voice, retime a pilot, inspect every used state, then build a release buffer. No elapsed writing hours or fixed production dates are claimed. Suggested release cadence is three/week only after readiness. Episode BACKLOG.md files list every dependent task and its rationale.\n\nEarlier logs, where present, remain in BACKLOG_PRE_WRITING.md as historical evidence rather than current status.')
 write(ROOT/'planning/WRITING_DASHBOARD.md','\n'.join(dashboard));write(ROOT/'planning/AUDIO_INDEX.md','\n'.join(audios))
 write(ROOT/'planning/WRITING_MANIFEST.json',json.dumps(dict(generated_at=stamp,scope='eight seasons, 80 authored six-scene drafts',media_generated=False,episodes=manifest),ensure_ascii=False,indent=2))
 print(json.dumps(dict(episodes=len(episodes),scenes=sum(len(e['beats']) for e in episodes),added_character_records=len(chars)-len(base),min_estimated_seconds=min(x['board_seconds'] for x in manifest),max_estimated_seconds=max(x['board_seconds'] for x in manifest)),indent=2))

if __name__=='__main__':main()
