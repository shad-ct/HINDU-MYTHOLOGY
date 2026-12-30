"""Local, offline, lazy-loaded browser for the rendered character library."""
from pathlib import Path
import json,html
root=Path(__file__).resolve().parents[1]
reg=json.loads((root/'characters/registry.json').read_text())
cards=[]
for d in reg['characters']:
    imgs=sorted((root/'characters'/d['slug']/'previews').glob('review-sheet-v*.png'))
    image=f'{d["slug"]}/previews/{imgs[-1].name}' if imgs else None
    esc=html.escape
    search=esc(' '.join([d['id'],d['name'],d['ml'],*d['aliases']]),quote=True)
    seasons=','.join(map(str,d['seasons']))
    state='rendered' if image else 'pending'
    visual=f'<a href="{image}" target="_blank"><img loading="lazy" src="{image}" alt="{esc(d["ml"])} character review sheet"></a>' if image else '<div class="missing">Image pending</div>'
    cards.append(f'''<article data-search="{search}" data-seasons="{seasons}" data-state="{state}"><div class="visual">{visual}</div><div class="body"><div class="meta">{esc(d['id'])} · S{', S'.join(map(str,d['seasons']))} · {state}</div><h2>{esc(d['ml'])}</h2><p class="name">{esc(d['name'])}</p><p>{esc(d['design'])}</p><nav><a href="{d['slug']}/DESIGN.md">Design</a><a href="{d['slug']}/PROMPTS.md">Prompts</a><a href="{d['slug']}/BACKLOG.md">Backlog</a></nav></div></article>''')
have=sum(bool(list((root/'characters'/d['slug']/'previews').glob('review-sheet-v*.png'))) for d in reg['characters'])
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>കഥാനേരം — Character review</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#171c20;color:#eee5d6;font:16px/1.6 system-ui,sans-serif}header,main{max-width:1500px;margin:auto;padding:24px}header{padding-top:44px}h1{font-size:clamp(28px,5vw,48px);line-height:1.2;margin:12px 0}h2{font-size:23px;margin:8px 0 0}.eyebrow,.meta{font-size:12px;color:#b89450;letter-spacing:.06em}.lede{max-width:850px;color:#c4c4bc}.controls{display:flex;gap:12px;flex-wrap:wrap;margin:24px 0 12px}input,select{font:inherit;background:#222b30;border:1px solid #526064;color:inherit;border-radius:4px;padding:12px}input{flex:1;min-width:220px}a{color:#d9ba7d}#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,390px),1fr));gap:24px}article{background:#20282c;border:1px solid #354248;border-radius:5px;overflow:hidden}article[hidden]{display:none}.visual{aspect-ratio:3/2;background:#292c2c;display:grid;place-items:center}.visual img{width:100%;height:100%;object-fit:contain;display:block}.visual a{display:block;width:100%;height:100%}.body{padding:20px}.body p{font-size:14px;color:#c4c4bc}.body .name{color:#eee5d6;margin:0}nav{display:flex;gap:18px;font-size:14px}.missing{color:#a8ada9}#count{font-size:14px;color:#b89450}footer{padding:30px 24px;text-align:center;color:#a8ada9}button{cursor:pointer}.hint{font-size:14px}
</style>
<header><div class="eyebrow">KATANIRAM · CHARACTER LIBRARY</div><h1>കഥാപാത്രരൂപങ്ങൾ</h1><p class="lede">All 154 planned subjects in one review library. Click any sheet to inspect the full image. Every design is a draft; generated coverage does not imply approval or completion of every alternate age, costume and transformation.</p><p class="hint">Rendered coverage: <strong>__COVERAGE__ / 154</strong> · <a href="REVIEW.md">Markdown gallery</a> · <a href="../planning/CHARACTER_RENDER_PROGRESS.md">Execution backlog</a></p><div class="controls"><input id="search" aria-label="Search characters" placeholder="Search Malayalam or English name / ID"><select id="season" aria-label="Filter season"><option value="">All seasons</option><option value="1">Season 1 — Mahabharata</option><option value="2">Season 2 — Shiva</option><option value="3">Season 3 — Krishna</option><option value="4">Season 4 — Ramayana</option></select><select id="state" aria-label="Filter image status"><option value="">All image statuses</option><option value="rendered">Rendered</option><option value="pending">Pending</option></select></div><div id="count" aria-live="polite"></div></header><main><section id="grid">__CARDS__</section></main><footer>Offline review file · no analytics, network assets or uploads · Original prompts and logs remain beside each image.</footer><script>
const cards=[...document.querySelectorAll('article')];const search=document.getElementById('search'),season=document.getElementById('season'),state=document.getElementById('state');function update(){const term=search.value.toLocaleLowerCase().trim();let count=0;for(const card of cards){const keep=(!term||card.dataset.search.toLocaleLowerCase().includes(term))&&(!season.value||card.dataset.seasons.split(',').includes(season.value))&&(!state.value||card.dataset.state===state.value);card.hidden=!keep;if(keep)count++;}document.getElementById('count').textContent=count+' of '+cards.length+' subjects shown';}for(const el of[search,season,state])el.addEventListener('input',update);update();
</script></html>'''
page=page.replace('__COVERAGE__',str(have)).replace('__CARDS__','\n'.join(cards))
(root/'characters/REVIEW.html').write_text(page)
print(f'Offline review gallery updated: {have}/154 rendered.')
