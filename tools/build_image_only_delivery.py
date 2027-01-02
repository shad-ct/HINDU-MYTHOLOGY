#!/usr/bin/env python3
"""Validate and index existing S01E06–12 stills; never generate video or audio."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
import datetime
import hashlib
import html
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
SEASON = ROOT / 'seasons/season-01'


def main():
    batch = json.loads((SEASON / 'BATCH_PRODUCTION_EP05-12.json').read_text())
    jobs = sorted((j for j in batch['jobs'] if 6 <= j['episode_number'] <= 12),
                  key=lambda j: (j['episode_number'], j['order']))
    assert len(jobs) == 42
    assert len({j['id'] for j in jobs}) == 42
    report = dict(scope='images only', checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  count=42, episodes=[], video_or_audio_created=False)
    sections = []
    overview = ['# Season 1 Episodes 6–12 — image delivery', '',
                '**42 selected scene stills: six per episode. Images only.**', '',
                '[Open the image gallery](IMAGE_REVIEW_EP06-12.html) · '
                '[Generation continuation log](IMAGE_CONTINUATION_LOG.json)', '',
                'Earlier image alternatives and existing media are preserved. '
                'No new video or audio is produced by this delivery.', '',
                '| Episode | Ordered images | Contact sheet |', '| --- | --- | --- |']
    for n in range(6, 13):
        local = [j for j in jobs if j['episode_number'] == n]
        assert [j['order'] for j in local] == list(range(1, 7))
        ep = SEASON / f'episodes/episode-{n:02}'
        code = f'S01E{n:02}'
        records = []
        cards = []
        # Thumbnails are solely for inspection; source PNG pixels are untouched.
        sheet = Image.new('RGB', (780, 960), '#11151c')
        draw = ImageDraw.Draw(sheet)
        sequence = [f'# {code} — image sequence and usage', '',
                    '**Status: 6/6 selected stills generated and available. Latest scope: images only.**', '',
                    'Follow this shot order in the future edit. Narration timing and captions '
                    'belong to the later video task; these images contain no baked-in captions.', '',
                    '| Order | Selected PNG | Story use |', '| ---: | --- | --- |']
        for i, job in enumerate(local):
            asset = ep / job['asset']
            assert job['status'] == 'generated', job['id']
            assert asset.is_file(), asset
            with Image.open(asset) as im:
                im.verify()
            with Image.open(asset) as im:
                size = list(im.size)
                assert abs(im.width / im.height - 9 / 16) < .01, (job['id'], size)
                thumb = ImageOps.contain(im.convert('RGB'), (240, 426))
                x, y = 10 + (i % 3) * 260, 28 + (i // 3) * 480
                sheet.paste(thumb, (x + (240 - thumb.width) // 2, y))
                draw.text((x, y - 19), job['id'], fill='#f5dbab')
            sha = hashlib.sha256(asset.read_bytes()).hexdigest()
            records.append(dict(id=job['id'], asset=job['asset'], dimensions=size,
                                bytes=asset.stat().st_size, sha256=sha,
                                visual_review='basic composition reviewed; final edit review remains'))
            href = f'episodes/episode-{n:02}/{job["asset"]}'
            cards.append(f'<figure><a href="{html.escape(href)}" target="_blank">'
                         f'<img loading="lazy" src="{html.escape(href)}" '
                         f'alt="{html.escape(job["staging"])}" width="{size[0]}" height="{size[1]}"></a>'
                         f'<figcaption><b>{job["id"]}</b><p>{html.escape(job["staging"])}</p>'
                         f'<a href="{html.escape(href)}" download>Download PNG</a>'
                         f'<span>{size[0]} × {size[1]}</span></figcaption></figure>')
            sequence.append(f'| {job["order"]} | [{asset.name}]({job["asset"]}) | '
                            f'{job["staging"].replace("|", "/")} |')
        review = ep / 'production/review'
        review.mkdir(parents=True, exist_ok=True)
        sheet.save(review / 'image-only-contact-sheet.jpg', quality=92)
        sequence += ['', '## Usage notes', '',
                     '- Use the selected filenames above; earlier numbered versions remain alternatives.',
                     '- Keep each shot’s character age, disguise, jewellery and before/after state consistent.',
                     '- Transition instructions in story-use notes describe a future edit, not animation embedded in the PNG.',
                     '- Caption placement and any camera movement will be checked against the supplied recording later.',
                     '- Existing video exports are historical material; this task creates images and documentation only.', '',
                     '[Contact sheet](production/review/image-only-contact-sheet.jpg) · '
                     '[Prompt set](production/source/IMAGE_PROMPTS.md) · '
                     '[Image manifest](production/source/image-manifest.json)', '']
        seq = ep / 'IMAGE_SEQUENCE.md'
        backup = ep / 'production/source/IMAGE_SEQUENCE-before-images-only.md'
        if seq.exists() and not backup.exists():
            shutil.copy2(seq, backup)
        seq.write_text('\n'.join(sequence))
        (ep / 'production/source/image-manifest.json').write_text(json.dumps(local, ensure_ascii=False, indent=2) + '\n')
        prompts = [f'# {code} — selected image prompts', '',
                   'One still per shot. Updated prompts reflect the selected generation; '
                   'earlier planning prompts remain in the JSON where applicable.', '']
        for j in local:
            prompts += [f'## {j["id"]}', '', f'Selected file: `{j["asset"]}`', '',
                        j['prompt'], '', 'References:', '']
            prompts += [f'- `{ref}`' for ref in j['references']]
            prompts += ['']
        (ep / 'production/source/IMAGE_PROMPTS.md').write_text('\n'.join(prompts))
        recordings = list(ep.glob('*.wav')) + list(ep.glob('*.WAV'))
        tracker = [f'# {code} — production tracker', '',
                   '- Images: 6/6 selected PNGs available; dimensions and file integrity checked.',
                   '- Basic visual check: character state, composition and non-graphic staging reviewed.',
                   '- Latest user instruction: images only; video production is deferred.',
                   '- New video/audio generation in this continuation: none.',
                   f'- Existing local WAV files: {len(recordings)}; preserved unchanged.',
                   '- Earlier image versions and existing video exports: preserved unchanged.',
                   '- Final edit, captions and recording alignment: separate future work.', '',
                   '[Image order](IMAGE_SEQUENCE.md) · '
                   '[Contact sheet](production/review/image-only-contact-sheet.jpg)', '']
        (ep / 'PRODUCTION_TRACKER.md').write_text('\n'.join(tracker))
        (review / 'IMAGE_ONLY_VALIDATION.json').write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n')
        sections.append(f'<section id="episode-{n}"><h2>Episode {n:02} <small>{code} · six stills</small></h2>'
                        f'<div class="grid">{"".join(cards)}</div></section>')
        overview.append(f'| {code} | [Shot order](episodes/episode-{n:02}/IMAGE_SEQUENCE.md) | '
                        f'[Review sheet](episodes/episode-{n:02}/production/review/image-only-contact-sheet.jpg) |')
        report['episodes'].append(dict(code=code, images=records, local_wav_count=len(recordings)))
    nav = ''.join(f'<a href="#episode-{n}">{n:02}</a>' for n in range(6, 13))
    page = '''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kathaneram · Episodes 6–12 stills</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#10141a;color:#e8e3d8;font:16px/1.6 system-ui,sans-serif}
header,main,footer{max-width:1300px;margin:auto;padding:36px 28px}header{padding-top:55px;border-bottom:1px solid #343332}
.eyebrow{letter-spacing:.18em;color:#d7b37b;font-size:12px}h1{font:clamp(32px,5vw,62px)/1.1 Georgia,serif;margin:14px 0}
.intro{color:#b7b6b2;max-width:650px}nav{display:flex;gap:10px;flex-wrap:wrap;margin-top:24px}a{color:#e8c28b;text-underline-offset:4px}
nav a{padding:7px 16px;border:1px solid #57504a;text-decoration:none;border-radius:4px}section{margin-bottom:60px;scroll-margin-top:24px}
h2{font:30px Georgia,serif}small{font:13px system-ui,sans-serif;color:#aaa;margin-left:16px}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
figure{margin:0;background:#1a2028;border:1px solid #2c333d}img{display:block;width:100%;height:auto}figcaption{padding:16px}b{font-size:13px;letter-spacing:.08em}
figcaption p{color:#b9bec4;font-size:14px;margin:8px 0 14px;min-height:66px}figcaption span{float:right;font-size:12px;color:#a3a5aa}
footer{border-top:1px solid #343332;color:#aaa;font-size:13px}@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.grid{grid-template-columns:1fr}header,main,footer{padding:24px 18px}small{display:block;margin:10px 0}}
</style><header><div class="eyebrow">KATHANERAM · SEASON ONE</div><h1>Stories, frame by frame.</h1>
<p class="intro">Episodes 6–12 · 42 selected scene stills. Open a frame for its original PNG, or follow each episode’s six-shot order.</p>
<nav aria-label="Episodes">''' + nav + '</nav></header><main>' + ''.join(sections) + '''</main>
<footer>Image-only delivery. Original PNGs and previous alternatives remain in their episode folders. Updated shot-order notes and prompts are provided alongside each set.</footer></html>'''
    (SEASON / 'IMAGE_REVIEW_EP06-12.html').write_text(page)
    (SEASON / 'IMAGE_DELIVERY_EP06-12.md').write_text('\n'.join(overview) + '\n')
    (SEASON / 'IMAGE_DELIVERY_EP06-12.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print('Verified 42 selected PNGs in 7 episodes; wrote gallery, contact sheets, order notes and integrity records. No video/audio operations.')


if __name__ == '__main__':
    main()
