#!/usr/bin/env python3
"""Reproducible S01E04 simple-cut render (Episode 4 exception honored).

User narration + Malayalam captions + simple hard cuts ONLY.
No background music, SFX, transitions, zoompan, color grading,
overlay gradients, or decorative animation.
Original source recording is never modified.
"""
from pathlib import Path
import hashlib
import json
import math
import re
import subprocess
import wave
from PIL import Image, ImageDraw, ImageFont, ImageOps

P = Path(__file__).resolve().parents[1]          # .../episode-04/ep4-antigrvity
EP = P.parent                                    # .../episode-04
VOICE = EP / "Generated Audio December 31, 2026 - 11_20AM.wav"
FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf"
W, H, FPS = 1080, 1920, 24
CAPTION_FONT_SIZE = 48
CAPTION_MAX_WIDTH = 840


def run(args):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
        cwd=P,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{r.stderr}")


def clock(t: float, ass: bool = False) -> str:
    if ass:
        n = round(t * 100)
        return f"{n // 360000}:{n // 6000 % 60:02}:{n // 100 % 60:02}.{n % 100:02}"
    n = round(t * 1000)
    return f"{n // 3600000:02}:{n // 60000 % 60:02}:{n // 1000 % 60:02},{n % 1000:03}"


def balanced_wrap(text: str, size: int = CAPTION_FONT_SIZE, max_width: int = CAPTION_MAX_WIDTH):
    font = ImageFont.truetype(FONT_PATH, size)
    if font.getlength(text) <= max_width:
        return [text]
    words = text.split()
    if len(words) < 2:
        return [text]
    # Try every balanced 2-line split first to avoid ugly orphan single words.
    best_pair = None
    best_score = float("inf")
    for k in range(1, len(words)):
        l1 = " ".join(words[:k])
        l2 = " ".join(words[k:])
        w1 = font.getlength(l1)
        w2 = font.getlength(l2)
        if w1 <= max_width and w2 <= max_width:
            score = abs(w1 - w2) + (200 if len(words[k:]) == 1 else 0)
            if score < best_score:
                best_score = score
                best_pair = [l1, l2]
    if best_pair is not None:
        return best_pair
    # Fallback greedy wrap (should not occur for our split cues).
    out, line = [], ""
    for w in words:
        cand = (line + " " + w).strip()
        if line and font.getlength(cand) > max_width:
            out.append(line)
            line = w
        else:
            line = cand
    if line:
        out.append(line)
    return out


def prepare():
    (P / "exports").mkdir(parents=True, exist_ok=True)
    (P / "review").mkdir(parents=True, exist_ok=True)
    with wave.open(str(VOICE)) as w:
        audio_duration = w.getnframes() / w.getframerate()
    paragraphs = [
        re.sub(r"<[^>]+>\s*", "", s).strip()
        for s in (EP / "AUDIO_TAGGED.txt").read_text(encoding="utf-8").strip().split("\n\n")
    ]
    assert len(paragraphs) == 6, f"Expected 6 paragraphs, got {len(paragraphs)}"

    timing = json.loads((P / "source/phrase-timing.json").read_text(encoding="utf-8"))
    cues = []
    for row in timing:
        lines = balanced_wrap(row["text"])
        assert len(lines) <= 2, f"Caption exceeded 2 lines: {row['text']} -> {lines}"
        cues.append({
            "start": round(row["start"], 3),
            "end": round(row["end"], 3),
            "text": row["text"],
            "lines": lines,
        })

    # Verify exact spoken text preservation against AUDIO_TAGGED.txt (tags stripped).
    assert "".join("".join(c["text"].split()) for c in cues) == "".join(
        "".join(p.split()) for p in paragraphs
    ), "Caption text mismatch against AUDIO_TAGGED.txt!"
    # Verify chronological ordering and no overlaps.
    assert all(0.0 <= c["start"] < c["end"] for c in cues)
    assert all(a["end"] <= b["start"] for a, b in zip(cues, cues[1:]))

    frames_total = math.ceil(audio_duration * FPS)
    duration = frames_total / FPS
    starts = json.loads((P / "source/scene-starts.json").read_text(encoding="utf-8"))
    scenes = []
    for i, item in enumerate(starts):
        t0 = item["start"]
        t1 = starts[i + 1]["start"] if i + 1 < len(starts) else duration
        f0 = round(t0 * FPS)
        f1 = frames_total if i + 1 == len(starts) else round(t1 * FPS)
        scenes.append({
            "id": item["id"],
            "start": round(f0 / FPS, 6),
            "end": round(f1 / FPS, 6),
            "duration": round((f1 - f0) / FPS, 6),
            "frames": f1 - f0,
            "image": item["image"],
            "description": item["description"],
        })

    assert sum(s["frames"] for s in scenes) == frames_total

    timeline = {
        "episode": "S01E04",
        "treatment": "Simple cuts with original narration and Malayalam captions only (Episode 4 exception honored).",
        "width": W,
        "height": H,
        "fps": FPS,
        "audio_duration": audio_duration,
        "duration": duration,
        "total_frames": frames_total,
        "audio_source": str(VOICE.relative_to(EP)),
        "audio_sha256": hashlib.sha256(VOICE.read_bytes()).hexdigest(),
        "effects_applied": [],
        "music_applied": False,
        "sfx_applied": False,
        "transitions": "hard_cut_only",
        "grading_applied": False,
        "decorative_animation": False,
        "timing_method": (
            "Manual waveform silence-detection and chunk-listened phrase-level mapping "
            "against the supplied WAV; not certified word-level forced alignment."
        ),
        "caption_source_note": (
            "Matches actual spoken narration in AUDIO_TAGGED.txt (SH03 uses കൗരവവീരന്മാർ, "
            "matching the recording rather than older CAPTIONS.md draft wording ദുര്യോധനൻ)."
        ),
        "scenes": scenes,
    }
    (P / "source/timeline.json").write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (P / "source/captions.json").write_text(
        json.dumps(
            [{"start": c["start"], "end": c["end"], "text": c["text"]} for c in cues],
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    srt = "\n\n".join(
        f"{i + 1}\n{clock(c['start'])} --> {clock(c['end'])}\n" + "\n".join(c["lines"])
        for i, c in enumerate(cues)
    ) + "\n"
    (P / "exports/S01E04-captions-ml.srt").write_text(srt, encoding="utf-8")
    (P / "exports/S01E04-captions-ml.vtt").write_text(
        "WEBVTT\n\n" + srt.replace(",", "."), encoding="utf-8"
    )

    # Clean, static, un-animated ASS captions (no \fad or decorative motion).
    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {W}\n"
        f"PlayResY: {H}\n"
        "WrapStyle: 2\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,Noto Sans Malayalam,{CAPTION_FONT_SIZE},"
        "&H00F4EFE6,&H00F4EFE6,&H000D1113,&H80000000,0,0,0,0,100,100,0,0,1,3,1,2,90,120,270,1\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = [
        f"Dialogue: 0,{clock(c['start'], True)},{clock(c['end'], True)},Default,,0,0,0,,{'\\N'.join(c['lines'])}"
        for c in cues
    ]
    (P / "source/captions.ass").write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return timeline, cues


def make_cover():
    # Plain static export thumbnail with concise episode title (no effect on videos).
    im = ImageOps.fit(Image.open(P / "assets/shot-01.png"), (W, H), method=Image.Resampling.LANCZOS).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(1320, H):
        alpha = int(190 * (y - 1320) / (H - 1320))
        d.line((0, y, W, y), fill=(10, 14, 16, alpha))
    d.text((80, 1440), "ഘടോൽക്കചൻ", font=ImageFont.truetype(BOLD_PATH, 78), fill="#F4EFE6")
    d.text((80, 1560), "ഒരു തവണ മാത്രം ഉപയോഗിക്കാവുന്ന ആയുധം", font=ImageFont.truetype(FONT_PATH, 38), fill="#E3D4B6")
    ml_meta_font = ImageFont.truetype(FONT_PATH, 30)
    latin_meta_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
    prefix = "മഹാഭാരതം  /  "
    d.text((80, 1665), prefix, font=ml_meta_font, fill="#CDB88D")
    px = 80 + ml_meta_font.getlength(prefix)
    d.text((px, 1669), "S01E04", font=latin_meta_font, fill="#CDB88D")
    Image.alpha_composite(im, ov).convert("RGB").save(P / "exports/S01E04-cover.jpg", quality=94)


def render():
    timeline, cues = prepare()
    make_cover()
    concat_lines = []
    for i, s in enumerate(timeline["scenes"]):
        img_path = P / s["image"]
        if not img_path.exists():
            raise FileNotFoundError(f"Missing shot image: {img_path}")
        seg = P / f"review/scene-{i + 1:02}.mp4"
        # Static image held for exact frame count — no zoompan, no grading, no overlay.
        vf = (
            f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},setsar=1,format=yuv420p"
        )
        run([
            "-loop", "1",
            "-framerate", str(FPS),
            "-i", img_path,
            "-vf", vf,
            "-frames:v", str(s["frames"]),
            "-r", str(FPS),
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-video_track_timescale", "24000",
            seg,
        ])
        concat_lines.append(f"file 'scene-{i + 1:02}.mp4'\n")
        print(f"Scene {i + 1}/{len(timeline['scenes'])} ({s['id']}, {s['frames']}f) ready", flush=True)

    (P / "review/concat.txt").write_text("".join(concat_lines), encoding="utf-8")
    run([
        "-f", "concat",
        "-safe", "0",
        "-i", "review/concat.txt",
        "-c", "copy",
        "exports/S01E04-picture-master.mp4",
    ])
    print("S01E04-picture-master.mp4 ready", flush=True)

    # Mux original narration untouched (only apad for <1 frame tail to match video duration).
    for captioned in (False, True):
        out_name = "S01E04-captioned.mp4" if captioned else "S01E04-clean.mp4"
        args = ["-i", "exports/S01E04-picture-master.mp4", "-i", VOICE]
        if captioned:
            args += [
                "-vf", "ass=source/captions.ass",
                "-c:v", "libx264",
                "-preset", "fast",
                "-crf", "18",
                "-pix_fmt", "yuv420p",
            ]
        else:
            args += ["-c:v", "copy"]
        args += [
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-af", "apad",
            "-t", f"{timeline['duration']:.6f}",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "48000",
            "-movflags", "+faststart",
            f"exports/{out_name}",
        ]
        run(args)
        print(f"{out_name} ready", flush=True)

    print(json.dumps({
        "duration": timeline["duration"],
        "total_frames": timeline["total_frames"],
        "scenes": len(timeline["scenes"]),
        "caption_cues": len(cues),
    }, indent=2), flush=True)


if __name__ == "__main__":
    render()
