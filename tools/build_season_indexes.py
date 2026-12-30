from pathlib import Path
import re,json,datetime
root=Path(__file__).resolve().parents[1]
registry=json.loads((root/'characters/registry.json').read_text())['characters']
now=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
titles={1:'മഹാഭാരതം — യുദ്ധത്തിന് പിന്നിലെ കഥകൾ',2:'ശിവന്റെ അത്ഭുതകഥകൾ',3:'കൃഷ്ണന്റെ അറിയാത്ത കഥകൾ',4:'രാമായണം — കഥകളും തീരുമാനങ്ങളും'}
for season in range(1,5):
    folder=root/'seasons'/f'season-{season:02}'
    folder.mkdir(parents=True,exist_ok=True)
    if season==2:
        eps=['മാർക്കണ്ഡേയൻ','വൃകാസുരൻ','നീലകണ്ഠൻ','ഗംഗാവതരണം','കിരാതാർജുനീയം','രാവണനും കൈലാസവും','അന്ധകാസുരൻ','ജലന്ധരൻ']
        src='02.md'
    else:
        src=f'season{season}.md'
        eps=re.findall(r'^## \*\*EPISODE \d+ — (.+?)\*\*', (root/src).read_text(),re.M)
    intro={1:'An anthology of skill, exclusion, generosity, war, duty and sacrifice. This release order is thematic rather than epic chronology.',2:'A Shaiva collection about devotion, dangerous boons, cosmic intervention and moral consequences. Verify the version of each Puranic story before scripting.',3:'Childhood wonder and protection develop into separation, kingship and friendship. Infant, pastoral and adult Krishna require linked yet distinct age-state references.',4:'Early encounters, exile, forest alliances, the Lanka mission, war and an emotionally complex return. Royal, exile and captive states must be tracked consistently.'}[season]
    rows=[]
    for n,title in enumerate(eps,1):
        ef=folder/'episodes'/f'episode-{n:02}'
        ef.mkdir(parents=True,exist_ok=True)
        (ef/'README.md').write_text(f'''# S{season:02}E{n:02} — {title}

**Status:** source topic preserved; full rewrite and production package pending character review.

[Season](../../README.md) · [Episode backlog](BACKLOG.md) · [Character master](../../../../characters/README.md)

Release position: {n} of {len(eps)}. Planning source: [{src}](../../../../archive/originals/{src}). This link is source material, not a rewritten or fact-checked script. A scene-by-scene cast is deliberately not invented here before research.

## Required final package

Story world and selected tradition; complete mini-story and consequence; complete Malayalam narration with English performance cues; clean TTS transcript; measured timing; character IDs and costume/age states; shot list; image prompts; animation prompts and economical loop alternative; ambience and sound directions; Malayalam title, description, caption text and hashtags; thumbnail/cover concept and prompt; source notes; continuity checks and production log.

Episode format: 9:16, target 45–55 seconds, extend where needed within the user's sub-two-minute ceiling. No narration, audio or image is claimed to exist in this placeholder. This page establishes scope and tracking while character review is active.
''')
        (ef/'BACKLOG.md').write_text(f'''# S{season:02}E{n:02} — backlog

Created: {now}. Current phase: character-first preparation. No episode script or media produced.

| Task | Status | Why / completion evidence |
| --- | --- | --- |
| Preserve release topic and position | Done | {title}; position {n}/{len(eps)} |
| Verify source passage and tradition | Pending | Reliable passage references and variant notes |
| Audit necessary on-screen cast | Pending | Reuse master IDs; supporting names need not all appear |
| Review required character states | Pending | Reviewed design, age, costume, prop references |
| Write complete Malayalam script | Pending | Hook, context, decision, payoff and truthful next connection |
| Prepare directed and clean Google TTS inputs | Pending | Pronunciation test and measured delivery |
| Plan shot images and animation | Pending | Portrait composition plus economical loop option |
| Create audio / image / animation assets | Pending | Actual saved files and exact prompts |
| Write title, description, hashtags and cover prompt | Pending | Malayalam audience copy, no misleading claim |
| Review and export | Pending | Actual duration, continuity, subtitles and audio balance |
| Publish in order | Pending | User launch plan and final approved video |

Work entry: created this scope/backlog with local Python and the preserved roadmap to keep the whole series visible while developing characters. No elapsed duration measured. Next work depends on character review and research. No upload or publication was attempted.
''')
        rows.append(f'| {n:02} | [{title}](episodes/episode-{n:02}/README.md) | Planning only; script pending |')
    cast=[d for d in registry if season in d['seasons']]
    (folder/'README.md').write_text(f'''# Season {season:02} — {titles[season]}

**Phase:** character preparation; narrative rewrite pending review. **Episodes:** {len(eps)}.

[Series](../../README.md) · [Season backlog](BACKLOG.md) · [Character gallery](../../characters/REVIEW.md)

{intro}

## Preserved release order

| Episode | Topic | State |
| --- | --- | --- |
'''+ '\n'.join(rows)+'''

## Planned source-roster character library

This is the source inventory, not a final on-screen cast. Resolve required scenes and background/flashback roles during the episode rewrite. Characters shared with another season reuse the same ID and face.

'''+ '\n'.join(f'- [{d["ml"]} — {d["name"]}](../../characters/{d["slug"]}/DESIGN.md) · {d["id"]}' for d in cast)+f'''

## Production and release

English production directions; Malayalam audience copy; realistic cinematic portrait videos. Season 1 proposal: three episodes/week for four weeks, with daily release available once all twelve are completed. Later-season cadence follows pilot throughput. See the [series schedule](../../planning/AUDIO_AND_RELEASE.md). No dates or upload slots booked.

## Source and correction status

Original input: [{src}](../../archive/originals/{src}). Season 2's dedicated original file is empty; its order was recovered from 02.md. Read the [research ledger](../../planning/RESEARCH.md). Earlier claims and popular retellings are not silently adopted as verified fact.
''')
    (folder/'BACKLOG.md').write_text(f'''# Season {season:02} — work log and backlog

Created: {now}. {len(eps)} episode topics preserved; {len(cast)} shared-library subjects referenced from the source inventory.

| Work | State | Reason / method |
| --- | --- | --- |
| Preserve source plan | Done | Original archive and ordered topic index |
| Link character briefs | Drafted | Shared master IDs avoid season-specific redesign |
| Create episode backlogs | Done | Every episode has its own task log |
| Complete character renders and review | In progress globally | Actual image status in character gallery |
| Rewrite season narrative and episode summaries | Pending | Research and character-first review |
| Verify sources and continuity | Partial globally | Per-episode passage checks pending |
| Write Malayalam scripts and production packages | Pending | User requested characters first |
| Produce and publish episodes | Pending | No final assets or dates yet |

Tools: local Python 3, Markdown and JSON registry. Why: keep season-level scope visible without presenting an index as a finished production bible. No elapsed work duration measured. Proposed timing is in the series schedule; episode-specific completion dates are unset.
''')
print('Created four season indexes and 45 episode scope/backlog pairs.')
