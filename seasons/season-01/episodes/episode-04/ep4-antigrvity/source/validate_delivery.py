#!/usr/bin/env python3
"""Validate S01E04 simple-cut deliverables in ep4-antigrvity/."""
from pathlib import Path
import hashlib
import json
import subprocess
import wave
import numpy as np

P = Path(__file__).resolve().parents[1]
EP = P.parent
VOICE = EP / "Generated Audio December 31, 2026 - 11_20AM.wav"

t = json.loads((P / "source/timeline.json").read_text(encoding="utf-8"))
c = json.loads((P / "source/captions.json").read_text(encoding="utf-8"))

report = {
    "episode": "S01E04",
    "output_dir": str(P),
    "exception_compliance": {
        "effects_applied": t["effects_applied"],
        "music_applied": t["music_applied"],
        "sfx_applied": t["sfx_applied"],
        "transitions": t["transitions"],
        "grading_applied": t["grading_applied"],
        "decorative_animation": t["decorative_animation"],
    },
}

for name in ["S01E04-captioned.mp4", "S01E04-clean.mp4", "S01E04-picture-master.mp4"]:
    f = P / "exports" / name
    probe = json.loads(
        subprocess.run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )
    v = next(s for s in probe["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (1080, 1920), (name, v["width"], v["height"])
    assert v["avg_frame_rate"] == "24/1", (name, v["avg_frame_rate"])
    assert abs(float(v["duration"]) - t["duration"]) < 0.05, (name, v["duration"], t["duration"])
    assert int(v["nb_frames"]) == t["total_frames"], (name, v["nb_frames"], t["total_frames"])
    dec = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(f), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    assert dec.returncode == 0 and not dec.stderr, (name, dec.stderr)
    entry = {
        "video_duration": float(v["duration"]),
        "frames": int(v["nb_frames"]),
        "resolution": f"{v['width']}x{v['height']}",
        "fps": v["avg_frame_rate"],
        "size_bytes": f.stat().st_size,
        "full_decode": "passed",
    }
    if name != "S01E04-picture-master.mp4":
        a = next(s for s in probe["streams"] if s["codec_type"] == "audio")
        assert abs(float(a["duration"]) - t["duration"]) < 0.1, (name, a["duration"], t["duration"])
        entry["audio_duration"] = float(a["duration"])
        entry["audio_codec"] = a["codec_name"]
        entry["audio_sample_rate"] = int(a["sample_rate"])
    report[name] = entry

with wave.open(str(VOICE)) as w:
    original = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768.0

raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", str(P / "exports/S01E04-captioned.mp4"),
     "-vn", "-ac", "1", "-ar", "24000", "-f", "f32le", "-"],
    capture_output=True,
    check=True,
).stdout
decoded = np.frombuffer(raw, dtype=np.float32)
assert len(decoded) >= len(original)
corr = float(np.corrcoef(decoded[:len(original)], original)[0, 1])
assert corr > 0.98, f"Low audio correlation: {corr}"
report["narration"] = {
    "original_seconds": len(original) / 24000.0,
    "decoded_correlation": round(corr, 6),
    "complete_recording_retained": True,
    "source_sha256": hashlib.sha256(VOICE.read_bytes()).hexdigest(),
}

assert len(c) > 0
assert all(0.0 <= x["start"] < x["end"] <= t["duration"] for x in c)
assert all(a["end"] <= b["start"] for a, b in zip(c, c[1:]))
report["captions"] = {
    "cues": len(c),
    "ordered_nonoverlapping": True,
    "text_check": "Verified verbatim against stripped AUDIO_TAGGED.txt during build (SH03 uses കൗരവവീരന്മാർ).",
    "alignment": t["timing_method"],
}

(P / "review/validation.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
(P / "review/SHA256SUMS.txt").write_text(
    "".join(
        f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(P)}\n"
        for f in sorted((P / "exports").iterdir())
        if f.is_file()
    ),
    encoding="utf-8",
)
print(json.dumps(report, ensure_ascii=False, indent=2))
