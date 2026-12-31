#!/usr/bin/env python3
"""Verify the requested episode batch and save episode-local evidence."""
from pathlib import Path
import json, subprocess, hashlib, re, argparse
from PIL import Image

R = Path(__file__).resolve().parents[1]
S = R / 'seasons/season-01'

def validate(ep):
    folder = S / f'episodes/episode-{ep:02}'
    production = folder / 'production'
    ident = f'S01E{ep:02}'
    name = f'{ident}-effects-captioned.mp4' if ep == 5 else f'{ident}-silent-picture-preview.mp4'
    video = production / 'exports' / name
    result = {'episode': ident, 'video': str(video.relative_to(folder)), 'checks': []}
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(video)]))
    streams = probe['streams']
    v = next(s for s in streams if s['codec_type'] == 'video')
    assert (v['width'], v['height'], v['r_frame_rate']) == (1080, 1920, '24/1')
    assert v['pix_fmt'] == 'yuv420p'
    result['checks'].append('1080x1920, 24 fps, H.264-compatible 4:2:0 portrait video')
    audio = [s for s in streams if s['codec_type'] == 'audio']
    assert bool(audio) == (ep == 5)
    duration = float(probe['format']['duration'])
    expected = 66.7083333333 if ep == 5 else 60
    assert abs(duration - expected) < .12, (duration, expected)
    result['duration_seconds'] = duration
    result['audio_status'] = 'supplied narration plus ducked sound effects' if ep == 5 else 'intentionally silent provisional picture preview'
    decode = subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-threads', '2', '-i', str(video), '-f', 'null', '-'], capture_output=True, timeout=180)
    assert decode.returncode == 0, decode.stderr.decode()
    result['checks'].append('Full video/audio decode completed without errors')
    batch = json.loads((S / 'BATCH_PRODUCTION_EP05-12.json').read_text())
    jobs = [j for j in batch['jobs'] if j['episode_number'] == ep]
    assert len(jobs) == (8 if ep == 5 else 6)
    assert all(j['status'] == 'generated' for j in jobs)
    for job in jobs:
        with Image.open(folder / job['asset']) as image:
            image.verify()
    result['checks'].append(f'{len(jobs)} ordered image assets exist and decode')
    for doc in ['IMAGE_SEQUENCE.md', 'VIDEO_USAGE.md', 'PRODUCTION_TRACKER.md'] + ([] if ep == 5 else ['AUDIO_GENERATION.md']):
        content = (folder / doc).read_text()
        for target in re.findall(r'\]\(([^)]+)\)', content):
            if '://' not in target and not target.startswith('#'):
                assert (folder / target.split('#')[0]).exists(), (doc, target)
    result['checks'].append('Episode handoff documents and local file links verified')
    if ep == 5:
        recording = production / 'audio/recordings/S01E05-narration-2_47PM-original.wav'
        sha = hashlib.sha256(recording.read_bytes()).hexdigest()
        assert sha == '44467e7bf5b15b8316b18b690b76f31e774877cce81191136fa2053d8788135d'
        result['recording_sha256'] = sha
        result['caption_review'] = 'Acoustic phrase timing; listening review remains outstanding.'
        result['checks'].append('Supplied 2_47PM narration preserved byte-for-byte')
    else:
        canonical = (folder / 'AUDIO_TAGGED.txt').read_text()
        blocks = re.findall(r'```(?:text)?\n(.*?)```', (folder / 'AUDIO_GENERATION.md').read_text(), re.S)
        strip = lambda text: ' '.join(re.sub(r'<[^>]*>', '', text).split())
        assert strip(blocks[-1]) == strip(canonical)
        result['checks'].append('Recording MD contains full canonical Malayalam narration')
    (production / 'review/DELIVERY_VALIDATION.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(f'{ident}: technical validation passed', flush=True)
    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('episodes', nargs='*', type=int, default=list(range(5, 13)))
    args = parser.parse_args()
    for ep in args.episodes:
        validate(ep)
