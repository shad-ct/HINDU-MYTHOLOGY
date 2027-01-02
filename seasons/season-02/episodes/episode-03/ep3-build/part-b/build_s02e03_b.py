#!/usr/bin/env python3
"""S02E03 Part B Cinematic Engine — ഹാലാഹലത്തിന്റെ കാർമേഘവും പാർവതിയുടെ സമ്മതവും.

Isolated build inside seasons/season-02/episodes/episode-03/ep3-build/part-b/.
ZERO synthetic white/pink/brown-noise beds, ZERO wind-only loops, ZERO rejected
tracks (#184/#205/#525). Scores exclusively from the approved Mixkit cue library
(audio-library/music/cues/*.wav) + sparse CC0 1.0 one-shot SFX in measured pauses.
Semantic pixel-masked C1 cv2.remap animation hugs actual smoke, waves, cloth,
and the hovering violet cosmic cloud orb without uncanny anatomy warping.
"""
from __future__ import annotations

import argparse
from collections import OrderedDict
from fractions import Fraction
import gc
import hashlib
import json
import math
import re
import subprocess
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import ndimage, signal

PART_DIR = Path(__file__).resolve().parent          # .../ep3-build/part-b
EP_DIR = PART_DIR.parent.parent                     # .../episode-03
REPO_ROOT = EP_DIR.parent.parent.parent.parent      # .../HINDU MYTHOLOGY
ASSETS_DIR = EP_DIR / "production/assets"
TAGGED_PATH = EP_DIR / "parts/PART_B_TAGGED.txt"
SFX_ROOT = Path.home() / ".gemini/config/skills/sound-effects/sfx"
SFX_MANIFEST = SFX_ROOT / "manifest.json"

FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf"
LATIN_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W, H, FPS, SR = 1080, 1920, 24, 48000
OVR_W, OVR_H = 1296, 2304     # 1.20x overscan canvas (~9 MB uint8)
GRID_W, GRID_H = 216, 384     # 1/6 res smooth C1 warp field
LIGHT_W, LIGHT_H = 270, 480   # 1/4 res smooth bloom/shafts/mist/motes
CAPTION_BASE_SIZE = 48
CAPTION_MAX_WIDTH = 840

YY_S, XX_S = np.mgrid[0:LIGHT_H, 0:LIGHT_W].astype(np.float32)
YY_NORM_S = np.linspace(0.0, 1.0, LIGHT_H, dtype=np.float32)[:, None]
ML_RUN_RE = re.compile(r"([\u0D00-\u0D7F\u200c\u200d]+)")
REJECTED_MIXKIT_IDS = {184, 205, 525}


def draw_mixed_text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str,
                    ml_font: ImageFont.FreeTypeFont, lat_font: ImageFont.FreeTypeFont,
                    fill, y_lat_offset: int = 4) -> float:
    x, y = float(xy[0]), float(xy[1])
    for part in ML_RUN_RE.split(text):
        if not part:
            continue
        is_ml = bool(ML_RUN_RE.fullmatch(part))
        fnt = ml_font if is_ml else lat_font
        draw.text((x, y if is_ml else y + y_lat_offset), part, font=fnt, fill=fill)
        x += float(fnt.getlength(part))
    return x


def run_ffmpeg(args, cwd: Path = PART_DIR):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{r.stderr}")


def clock(t: float, mode: str = "srt") -> str:
    t = max(0.0, float(t))
    if mode == "ass":
        n = round(t * 100)
        return f"{n // 360000}:{n // 6000 % 60:02}:{n // 100 % 60:02}.{n % 100:02}"
    n = round(t * 1000)
    sep = "." if mode == "vtt" else ","
    return f"{n // 3600000:02}:{n // 60000 % 60:02}:{n // 1000 % 60:02}{sep}{n % 1000:03}"


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def ease_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) * (1.0 - u)


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_wav_pcm_48k(path: Path, mono: bool = True) -> tuple[np.ndarray, float]:
    """Read raw PCM frames via wave module (bypasses buggy AI Studio byterate=96000 header)."""
    with wave.open(str(path), "rb") as w:
        nch = w.getnchannels()
        sw = w.getsampwidth()
        fr = w.getframerate()
        nf = w.getnframes()
        raw = w.readframes(nf)
    if sw == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width {sw} bytes in {path}")
    if nch > 1:
        data = data.reshape(-1, nch)
        if mono:
            data = data.mean(axis=1)
    true_dur = len(data) / float(fr)
    if fr != SR:
        ratio = Fraction(SR, fr).limit_denominator(100)
        data = signal.resample_poly(data, ratio.numerator, ratio.denominator, axis=0).astype(np.float32)
    return data, true_dur


def decode_audio_ffmpeg(path: Path, channels: int = 2, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path),
         "-ac", str(channels), "-ar", str(sr), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    arr = np.frombuffer(raw, dtype=np.float32).copy()
    return arr.reshape(-1, channels) if channels > 1 else arr


def write_wav_pcm16(path: Path, audio: np.ndarray, sr: int = SR):
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 0.99:
        audio = audio * (0.98 / peak)
    pcm = np.clip(audio * 32767.0, -32768, 32767).astype(np.int16)
    ch = 1 if pcm.ndim == 1 else pcm.shape[1]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def butter_filter(x: np.ndarray, cutoff, btype: str = "lowpass", order: int = 2, sr: int = SR) -> np.ndarray:
    sos = signal.butter(order, cutoff, btype=btype, fs=sr, output="sos")
    return signal.sosfiltfilt(sos, x, axis=0).astype(np.float32)


def resample_pitch_rate(clip: np.ndarray, pitch_rate: float) -> np.ndarray:
    if abs(pitch_rate - 1.0) < 1e-3:
        return clip
    rate = float(pitch_rate)
    if rate > 1.0:
        clip = butter_filter(clip, (SR * 0.45) / rate, btype="lowpass", order=2)
    frac = Fraction(1.0 / rate).limit_denominator(80)
    return signal.resample_poly(clip, frac.numerator, frac.denominator, axis=0).astype(np.float32)


def measure_ebur128(path: Path, mono: bool = False) -> dict:
    cmd = ["ffmpeg", "-nostats", "-i", str(path)]
    if mono:
        cmd += ["-ac", "1"]
    cmd += ["-af", "ebur128=peak=true", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stderr
    res = {}
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("I:") and "LUFS" in s:
            res["integrated_lufs"] = float(s.split("I:")[1].split("LUFS")[0].strip())
        elif s.startswith("LRA:") and "LU" in s:
            res["lra_lu"] = float(s.split("LRA:")[1].split("LU")[0].strip())
        elif s.startswith("Peak:") and "dBFS" in s:
            res["true_peak_dbfs"] = float(s.split("Peak:")[1].split("dBFS")[0].strip())
    return res


def load_overscan_bgr(asset_key: str) -> np.ndarray:
    path = ASSETS_DIR / f"S02E03-{asset_key}-v01.png"
    raw = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if raw is None:
        raise FileNotFoundError(f"Failed to read asset: {path}")
    ih, iw = raw.shape[:2]
    target_ar = OVR_W / float(OVR_H)
    cur_ar = iw / float(ih)
    if abs(cur_ar - target_ar) > 1e-4:
        if cur_ar > target_ar:
            nw = int(round(ih * target_ar))
            x0 = (iw - nw) // 2
            raw = raw[:, x0:x0 + nw]
        else:
            nh = int(round(iw / target_ar))
            y0 = (ih - nh) // 2
            raw = raw[y0:y0 + nh, :]
    return cv2.resize(raw, (OVR_W, OVR_H), interpolation=cv2.INTER_LANCZOS4)


# ---------------------------------------------------------------------------
# Stage 1: Signature Branding Overlay, Multi-line Malayalam Captions & Cover
# ---------------------------------------------------------------------------
def build_branding_overlay(timeline: dict) -> Path:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Rich scrim for crisp contrast over bright snowy Kailasa peaks (top-right RGB~160)
    for y in range(H):
        alpha = int(208 * max(0.0, (y - 1185) / (H - 1185)) ** 1.15)
        if y < 305:
            alpha = max(alpha, int(198 * (1.0 - y / 305.0) ** 1.25))
        if alpha > 0:
            d.line((0, y, W, y), fill=(13, 20, 20, alpha))

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    f_brand = ImageFont.truetype(BOLD_PATH, 36)
    f_code = ImageFont.truetype(LATIN_PATH, 22)
    f_title = ImageFont.truetype(FONT_PATH, 27)
    code_label = timeline["code_label"]
    footer_title = timeline["footer_title"]

    sd.text((70, 67), "കഥാനേരം", font=f_brand, fill=(0, 0, 0, 215))
    sd.text((W - 90, 82), code_label, font=f_code, anchor="ra", fill=(0, 0, 0, 220))
    sd.text((W // 2, 1782), footer_title, font=f_title, anchor="mm", fill=(0, 0, 0, 195))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=4.0))
    im = Image.alpha_composite(im, sh)

    d = ImageDraw.Draw(im)
    d.text((70, 65), "കഥാനേരം", font=f_brand, fill="#EEE5D6")
    d.text((W - 90, 80), code_label, font=f_code, anchor="ra", fill="#D1B37C")
    d.line((72, 142, W - 90, 142), fill=(184, 148, 80, 175), width=2)
    d.text((W // 2, 1780), footer_title, font=f_title, anchor="mm", fill="#CDB88D")

    out = PART_DIR / "assets/branding-overlay.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def _measure_px(text: str, font: ImageFont.FreeTypeFont) -> float:
    return float(font.getlength(text))


def _balanced_k_split(words: list[str], font: ImageFont.FreeTypeFont, max_w: int, k: int):
    n = len(words)
    if k == 1:
        line = " ".join(words)
        return [line] if _measure_px(line, font) <= max_w else None
    if k == 2:
        best, best_sc = None, float("inf")
        for i in range(1, n):
            l1, l2 = " ".join(words[:i]), " ".join(words[i:])
            w1, w2 = _measure_px(l1, font), _measure_px(l2, font)
            if w1 <= max_w and w2 <= max_w:
                sc = abs(w1 - w2) + (180.0 if (n - i) == 1 else 0.0)
                if sc < best_sc:
                    best_sc, best = sc, [l1, l2]
        return best

    widths = {}
    for i in range(n):
        cur = words[i]
        wlen = _measure_px(cur, font)
        if wlen <= max_w:
            widths[(i, i + 1)] = (cur, wlen)
        else:
            break
        for j in range(i + 2, n + 1):
            cur = cur + " " + words[j - 1]
            wlen = _measure_px(cur, font)
            if wlen <= max_w:
                widths[(i, j)] = (cur, wlen)
            else:
                break
    total_est = _measure_px(" ".join(words), font) / float(k)
    memo = {}

    def solve(idx: int, rem_k: int):
        if rem_k == 1:
            entry = widths.get((idx, n))
            if entry is None:
                return None
            return ((entry[1] - total_est) ** 2 + (18000.0 if (n - idx) == 1 else 0.0), [entry[0]])
        key = (idx, rem_k)
        if key in memo:
            return memo[key]
        best = None
        for nxt in range(idx + 1, n - rem_k + 2):
            entry = widths.get((idx, nxt))
            if entry is None:
                break
            tail = solve(nxt, rem_k - 1)
            if tail is None:
                continue
            sc = (entry[1] - total_est) ** 2 + tail[0]
            if best is None or sc < best[0]:
                best = (sc, [entry[0]] + tail[1])
        memo[key] = best
        return best

    res = solve(0, k)
    return res[1] if res else None


def wrap_caption_adaptive(text: str, max_w: int = CAPTION_MAX_WIDTH) -> tuple[list[str], int, float]:
    words = text.split()
    if not words:
        return [text], CAPTION_BASE_SIZE, 0.0
    attempts = [
        (48, 1), (48, 2),
        (44, 2), (42, 2), (42, 3),
        (38, 3), (36, 3), (36, 4),
        (32, 4), (30, 5),
    ]
    for fs, k in attempts:
        if len(words) < k:
            continue
        font = ImageFont.truetype(FONT_PATH, fs)
        lines = _balanced_k_split(words, font, max_w, k)
        if lines is not None:
            return lines, fs, max(_measure_px(ln, font) for ln in lines)

    fs = 30
    font = ImageFont.truetype(FONT_PATH, fs)
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if cur and _measure_px(cand, font) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines, fs, max(_measure_px(ln, font) for ln in lines)


def build_captions() -> tuple[Path, Path, Path, dict]:
    cues = json.loads((PART_DIR / "source/phrase-timing.json").read_text(encoding="utf-8"))
    tagged_raw = TAGGED_PATH.read_text(encoding="utf-8")
    expected_norm = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tagged_raw)).strip()
    actual_norm = re.sub(r"\s+", " ", " ".join(c["text"] for c in cues)).strip()
    if expected_norm != actual_norm:
        min_l = min(len(expected_norm), len(actual_norm))
        diff_i = next((i for i in range(min_l) if expected_norm[i] != actual_norm[i]), min_l)
        raise ValueError(
            f"Verbatim caption mismatch at char {diff_i}!\n"
            f"Expected: ...{expected_norm[max(0, diff_i-30):diff_i+60]}...\n"
            f"Actual:   ...{actual_norm[max(0, diff_i-30):diff_i+60]}..."
        )

    exports = PART_DIR / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    srt_blocks = [
        f"{i}\n{clock(c['start'], 'srt')} --> {clock(c['end'], 'srt')}\n{c['text']}\n"
        for i, c in enumerate(cues, 1)
    ]
    srt_text = "\n".join(srt_blocks)
    srt_path = exports / "S02E03-B-malayalam.srt"
    vtt_path = exports / "S02E03-B-malayalam.vtt"
    srt_path.write_text(srt_text, encoding="utf-8")
    vtt_path.write_text(
        "WEBVTT\n\n" + re.sub(r"(\d{2}:\d{2}:\d{2}),(\d{3})", r"\1.\2", srt_text),
        encoding="utf-8",
    )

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
        f"Style: Default,Noto Sans Malayalam,{CAPTION_BASE_SIZE},"
        "&H00E4F0F6,&H00E4F0F6,&H000C1013,&H98000000,0,0,0,0,100,100,0,0,1,3.2,1.6,2,100,100,265,1\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = []
    max_line_px, max_lines, min_fs = 0.0, 0, CAPTION_BASE_SIZE
    overflow_count, stepdown_count = 0, 0
    for c in cues:
        lines, fs, mx = wrap_caption_adaptive(c["text"], CAPTION_MAX_WIDTH)
        max_line_px = max(max_line_px, mx)
        max_lines = max(max_lines, len(lines))
        min_fs = min(min_fs, fs)
        if mx > CAPTION_MAX_WIDTH + 0.5:
            overflow_count += 1
        if fs < CAPTION_BASE_SIZE:
            stepdown_count += 1
        fs_tag = f"\\fs{fs}" if fs != CAPTION_BASE_SIZE else ""
        body = "\\N".join(lines)
        events.append(
            f"Dialogue: 0,{clock(c['start'], 'ass')},{clock(c['end'], 'ass')},Default,,0,0,0,,"
            f"{{\\fad(140,120){fs_tag}\\fscx96\\fscy96\\t(0,170,\\fscx100\\fscy100)}}{body}"
        )

    ass_path = PART_DIR / "source/captions.ass"
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    stats = {
        "verbatim_match": True,
        "source_script": "parts/PART_B_TAGGED.txt",
        "cue_count": len(cues),
        "max_line_px": round(max_line_px, 1),
        "max_allowed_px": CAPTION_MAX_WIDTH,
        "max_lines": max_lines,
        "min_font_size": min_fs,
        "stepdown_cues": stepdown_count,
        "overflow_lines": overflow_count,
        "timing_method": "20 ms RMS silence/pause map cross-checked with segmented ASR transcript of S02E03-B-narration-48k.wav; human listening check recommended.",
    }
    if overflow_count > 0:
        raise RuntimeError(f"Caption line overflow detected: {stats}")
    return srt_path, vtt_path, ass_path, stats


# ---------------------------------------------------------------------------
# Stage 2: Epic Approved Music Bed + Sparse CC0 SFX + -16.0 LUFS Master
# ---------------------------------------------------------------------------
def build_music_bed(D: float) -> tuple[Path, dict]:
    plan = json.loads((PART_DIR / "source/music-plan.json").read_text(encoding="utf-8"))
    xf = float(plan["crossfade_sec"])
    half_xf = xf * 0.5
    target_rms = db_to_lin(float(plan["per_cue_rms_target_dbfs"]))
    N = int(round(D * SR))
    half_n = int(round(half_xf * SR))
    xf_n = half_n * 2

    bed = np.zeros((N, 2), dtype=np.float32)
    segs = plan["segments"]
    eq_win = np.linspace(0.0, math.pi * 0.5, xf_n, dtype=np.float32)[:, None]
    fade_in_w = np.sin(eq_win)
    fade_out_w = np.cos(eq_win)

    seg_logs = []
    for idx, seg in enumerate(segs):
        mid = int(seg["source_mixkit_id"])
        if mid in REJECTED_MIXKIT_IDS:
            raise ValueError(f"FORBIDDEN Mixkit track ID #{mid} in music-plan.json!")
        cue_path = REPO_ROOT / seg["file"]
        if not cue_path.exists():
            raise FileNotFoundError(f"Missing approved music cue: {cue_path}")

        raw_cue, cue_dur = read_wav_pcm_48k(cue_path, mono=False)
        if raw_cue.ndim == 1:
            raw_cue = np.stack([raw_cue, raw_cue], axis=1)

        t0 = float(seg["timeline_start"])
        t1 = min(D, float(seg["timeline_end"]))
        ext_l = half_n if idx > 0 else 0
        ext_r = half_n if idx < len(segs) - 1 else 0

        dest_s = max(0, int(round(t0 * SR)) - ext_l)
        dest_e = min(N, int(round(t1 * SR)) + ext_r)
        need = dest_e - dest_s

        off_n = int(round(float(seg.get("cue_offset_sec", 0.0)) * SR))
        if off_n + need > len(raw_cue):
            raise RuntimeError(
                f"Cue {seg['cue_id']} too short ({cue_dur:.2f}s) for "
                f"offset {seg.get('cue_offset_sec', 0.0):.2f}s + needed {need / SR:.2f}s (NO looping allowed!)"
            )
        sl = raw_cue[off_n:off_n + need].copy()
        del raw_cue

        rms_raw = float(np.sqrt(np.mean(sl * sl))) + 1e-9
        gain = target_rms / rms_raw
        peak_after = float(np.max(np.abs(sl))) * gain
        if peak_after > 0.89:
            gain *= 0.89 / peak_after
        sl *= gain

        if idx > 0 and len(sl) >= xf_n:
            sl[:xf_n] *= fade_in_w
        if idx < len(segs) - 1 and len(sl) >= xf_n:
            sl[-xf_n:] *= fade_out_w

        bed[dest_s:dest_e] += sl
        seg_logs.append({
            "id": seg["id"],
            "cue_id": seg["cue_id"],
            "mixkit_id": mid,
            "title": seg["source_title"],
            "artist": seg["source_artist"],
            "timeline_start": t0,
            "timeline_end": t1,
            "cue_offset_sec": seg.get("cue_offset_sec", 0.0),
            "used_dur_sec": round(need / SR, 2),
            "raw_rms_dbfs": round(20.0 * math.log10(rms_raw), 2),
            "level_gain_db": round(20.0 * math.log10(gain), 2),
        })
        del sl

    fin_n = min(int(round(float(plan["fade_in_sec"]) * SR)), N // 8)
    fout_n = min(int(round(float(plan["fade_out_sec"]) * SR)), N // 6)
    bed[:fin_n] *= np.sin(np.linspace(0.0, math.pi * 0.5, fin_n, dtype=np.float32))[:, None]
    bed[-fout_n:] *= np.cos(np.linspace(0.0, math.pi * 0.5, fout_n, dtype=np.float32))[:, None]

    audio_dir = PART_DIR / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    raw_bed = audio_dir / "S02E03-B-music-raw.wav"
    eq_bed = audio_dir / "S02E03-B-music-eq.wav"
    final_bed = audio_dir / "S02E03-B-music-bed.wav"
    write_wav_pcm16(raw_bed, bed, SR)
    del bed
    gc.collect()

    eq_chain = plan["music_eq"]
    run_ffmpeg(["-i", raw_bed, "-af", eq_chain, "-ar", str(SR), "-c:a", "pcm_s16le", eq_bed])
    meas = measure_ebur128(eq_bed, mono=False)
    target_lufs = float(plan["music_target_lufs_pre_duck"])
    gain_db = target_lufs - meas.get("integrated_lufs", target_lufs)
    run_ffmpeg([
        "-i", eq_bed,
        "-af", f"volume={gain_db:.2f}dB,alimiter=limit=0.85:level=0:attack=5:release=60",
        "-ar", str(SR), "-c:a", "pcm_s16le", final_bed,
    ])
    raw_bed.unlink(missing_ok=True)
    eq_bed.unlink(missing_ok=True)
    post_m = measure_ebur128(final_bed, mono=False)
    return final_bed, {
        "plan_file": "source/music-plan.json",
        "eq": eq_chain,
        "target_pre_duck_lufs": target_lufs,
        "measured_pre_duck": post_m,
        "calibration_gain_db": round(gain_db, 2),
        "segments": seg_logs,
    }


def compute_anti_noise_qa(nar_48k: Path, music_bed: Path) -> dict:
    voice, _ = read_wav_pcm_48k(nar_48k, mono=True)
    music_st, _ = read_wav_pcm_48k(music_bed, mono=False)
    music_m = music_st.mean(axis=1) if music_st.ndim > 1 else music_st

    L = min(len(voice), len(music_m))
    v = voice[:L]
    m = music_m[:L]

    nperseg = 2048
    hop = 512
    f, _t, Z = signal.stft(m, fs=SR, window="hann", nperseg=nperseg, noverlap=nperseg - hop)
    mag2 = (np.abs(Z) ** 2) + 1e-18
    tot_pow = np.sum(mag2, axis=0)
    p_db = 10.0 * np.log10(np.maximum(tot_pow, 1e-18))
    active_m = p_db > (np.percentile(p_db, 50) - 18.0)
    p_act = mag2[:, active_m]
    flat_full = np.exp(np.mean(np.log(p_act), axis=0)) / np.maximum(np.mean(p_act, axis=0), 1e-18)
    band = (f >= 60.0) & (f <= 10500.0)
    p_band = mag2[band, :][:, active_m]
    flat_band = np.exp(np.mean(np.log(p_band), axis=0)) / np.maximum(np.mean(p_band, axis=0), 1e-18)
    med_flat = float(np.median(flat_full))
    p90_flat = float(np.percentile(flat_full, 90))
    med_flat_band = float(np.median(flat_band))
    p90_flat_band = float(np.percentile(flat_band, 90))
    hf_mask = f > 4500.0
    hf_ratio = float(np.sum(p_act[hf_mask, :]) / np.maximum(np.sum(p_act), 1e-18))

    win = int(0.05 * SR)
    nf = L // win
    v_rms = np.sqrt(np.mean(v[:nf * win].reshape(nf, win) ** 2, axis=1) + 1e-18)
    m_rms = np.sqrt(np.mean(m[:nf * win].reshape(nf, win) ** 2, axis=1) + 1e-18)
    speech_idx = (20.0 * np.log10(v_rms)) > -35.0
    v_active_db = float(20.0 * np.log10(np.sqrt(np.mean(v_rms[speech_idx] ** 2))))
    m_active_db = float(20.0 * np.log10(np.sqrt(np.mean(m_rms[speech_idx] ** 2))))
    sep_db = v_active_db - m_active_db
    music_full_rms_db = float(20.0 * np.log10(max(np.sqrt(np.mean(m * m)), 1e-9)))
    del voice, music_st, music_m, Z, mag2
    gc.collect()
    return {
        "active_music_frames": int(np.sum(active_m)),
        "total_stft_frames": int(len(active_m)),
        "music_median_spectral_flatness": round(med_flat, 6),
        "music_p90_spectral_flatness": round(p90_flat, 6),
        "music_passband_60_10500_median_flatness": round(med_flat_band, 6),
        "music_passband_60_10500_p90_flatness": round(p90_flat_band, 6),
        "flatness_pass_lt_0_03": (med_flat < 0.03) and (med_flat_band < 0.03),
        "music_hf_gt_4500hz_ratio": round(hf_ratio, 6),
        "music_hf_gt_4500hz_pct": round(hf_ratio * 100.0, 3),
        "music_full_rms_dbfs": round(music_full_rms_db, 2),
        "active_speech_voice_rms_dbfs_pre_duck": round(v_active_db, 2),
        "active_speech_music_rms_dbfs_pre_duck": round(m_active_db, 2),
        "voice_over_music_sep_db_pre_duck": round(sep_db, 2),
        "separation_pass_ge_16db": sep_db >= 16.0,
        "synthetic_noise_generators_used": False,
        "wind_ambience_loops_used": False,
    }


def load_sfx_license_lookup() -> dict:
    lookup = {}
    if SFX_MANIFEST.exists():
        m = json.loads(SFX_MANIFEST.read_text(encoding="utf-8"))
        for section in ("bundled", "default_kit"):
            for e in m.get(section, []):
                if e.get("file"):
                    lookup[e["file"]] = {
                        "license": e.get("license", "UNKNOWN"),
                        "license_url": e.get("license_url", ""),
                        "creator": e.get("creator"),
                        "title": e.get("title"),
                        "attribution": e.get("attribution") or e.get("credit") or e["file"],
                        "source_url": e.get("source_url", ""),
                        "manifest_section": section,
                    }
    return lookup


def build_audio(timeline: dict) -> tuple[Path, Path, Path, list, dict, dict, float, float]:
    D = float(timeline["duration"])
    N = int(round(D * SR))
    audio_dir = PART_DIR / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    voice_orig = PART_DIR / timeline["narration_file"]
    voice_pcm, true_dur = read_wav_pcm_48k(voice_orig, mono=True)
    nar_48k = audio_dir / "S02E03-B-narration-48k.wav"
    write_wav_pcm16(nar_48k, voice_pcm, SR)
    del voice_pcm

    music_bed, music_info = build_music_bed(D)
    anti_noise = compute_anti_noise_qa(nar_48k, music_bed)
    print(f"Music QA: {json.dumps(anti_noise)}", flush=True)
    if not anti_noise["flatness_pass_lt_0_03"]:
        raise RuntimeError(f"Music stem spectral flatness too high: {anti_noise}")

    sfx_cfg = json.loads((PART_DIR / "source/sfx-cues.json").read_text(encoding="utf-8"))
    lookup = load_sfx_license_lookup()
    sfx_bus = np.zeros((N, 2), dtype=np.float32)

    credits = [
        "S02E03 Part B (S02 / E03B) Audio, Music & SFX Credits",
        "=" * 66,
        f"Narration: User-supplied original WAV preserved byte-for-byte in audio/recordings/S02E03-B-narration-original.wav (true duration {true_dur:.2f}s at 24 kHz mono, header byterate=96000 quirk bypassed via wave.readframes() -> polyphase upsampled to 48 kHz; +{D - true_dur:.2f}s breathing tail).",
        "",
        "Background Music (Approved Mixkit Library — ZERO synthetic white/pink/brown noise, ZERO wind-only loops, ZERO rejected tracks #184/#205/#525):",
        "License: Mixkit Stock Music Free License (checked 2027-01-01; https://mixkit.co/license/#musicFree) — YouTube (incl. monetized), Instagram, TikTok allowed; no standalone redistribution or Content ID registration.",
    ]
    for sl in music_info["segments"]:
        credits.append(
            f"- [{sl['timeline_start']:.2f}s–{sl['timeline_end']:.2f}s] {sl['cue_id']}.wav "
            f"(Mixkit #{sl['mixkit_id']} '{sl['title']}' by {sl['artist']}, gain={sl['level_gain_db']:+.1f} dB, offset={sl['cue_offset_sec']:.1f}s)"
        )
    credits.extend([
        f"Music EQ: {music_info['eq']} | pre-duck integrated: {music_info['measured_pre_duck'].get('integrated_lufs')} LUFS | median spectral flatness: {anti_noise['music_median_spectral_flatness']} | voice-over-music sep (pre-duck): {anti_noise['voice_over_music_sep_db_pre_duck']} dB",
        "",
        "Sparse CC0 1.0 One-Shot SFX (bundled sound-effects skill; CC0 1.0 requires no attribution, logged for provenance):",
    ])

    used_files = set()
    placed_log = []
    for cue in sfx_cfg["cues"]:
        rel = cue["file"]
        src = SFX_ROOT / rel
        if not src.exists():
            raise FileNotFoundError(f"Missing CC0 SFX: {src}")
        clip = decode_audio_ffmpeg(src, channels=2, sr=SR)
        ts, te = cue.get("trim_start"), cue.get("trim_end")
        if ts is not None or te is not None:
            i0 = int(round((ts or 0.0) * SR))
            i1 = len(clip) if te is None else min(len(clip), int(round(float(te) * SR)))
            clip = clip[i0:i1].copy()
        pr = float(cue.get("pitch_rate", 1.0))
        if abs(pr - 1.0) >= 1e-3:
            clip = resample_pitch_rate(clip, pr)
        if "lowpass_hz" in cue:
            clip = butter_filter(clip, float(cue["lowpass_hz"]), btype="lowpass", order=2)

        fin = min(int(0.020 * SR), max(1, len(clip) // 4))
        clip[:fin] *= np.linspace(0.0, 1.0, fin, dtype=np.float32)[:, None]
        fout = min(int(float(cue.get("fade_out_sec", 0.20)) * SR), max(1, len(clip) // 2))
        clip[-fout:] *= np.linspace(1.0, 0.0, fout, dtype=np.float32)[:, None]
        clip *= db_to_lin(float(cue["gain_db"]))

        mono = np.mean(np.abs(clip), axis=1)
        mx_mono = max(float(np.max(mono)), 1e-6)
        peak_idx = int(np.argmax(mono))
        onset_idx = int(np.argmax(mono >= 0.10 * mx_mono))
        mode = cue.get("align_mode", "onset")
        anchor = int(round(float(cue["anchor_sec"]) * SR))
        if mode == "peak":
            start = anchor - peak_idx
        elif mode == "end":
            start = anchor - len(clip)
        else:
            start = anchor - onset_idx

        si0 = max(0, -start)
        di0 = max(0, start)
        di1 = min(N, start + len(clip))
        if di1 > di0:
            sfx_bus[di0:di1] += clip[si0:si0 + (di1 - di0)]

        meta = lookup.get(rel, {})
        placed_log.append({
            **cue,
            "start_sec": round(di0 / SR, 3),
            "end_sec": round(di1 / SR, 3),
            "peak_sec": round((start + peak_idx) / SR, 3),
            "license": meta.get("license", "UNKNOWN"),
            "manifest_section": meta.get("manifest_section", "unknown"),
        })
        if rel not in used_files:
            used_files.add(rel)
            lic = meta.get("license", "UNKNOWN")
            attr = meta.get("attribution") or rel
            url = meta.get("source_url", "")
            credits.append(f"- [{rel}] ({lic}) {attr} {url}".strip())

    sfx_path = audio_dir / "S02E03-B-sfx-stem.wav"
    write_wav_pcm16(sfx_path, sfx_bus, SR)
    del sfx_bus
    gc.collect()
    (PART_DIR / "review").mkdir(parents=True, exist_ok=True)
    (PART_DIR / "review/CREDITS-sfx.txt").write_text("\n".join(credits) + "\n", encoding="utf-8")

    raw_mix = audio_dir / "S02E03-B-mix-raw.wav"
    mix_path = audio_dir / "S02E03-B-mix.wav"
    graph = (
        f"[0:a]aresample={SR},aformat=channel_layouts=stereo,"
        f"apad,atrim=0:{D:.6f},highpass=f=70,"
        f"acompressor=threshold=-20dB:ratio=2.4:attack=8:release=140:makeup=2.2dB,"
        f"asplit=3[v_main][v_key_m][v_key_s];"
        f"[1:a]aresample={SR},atrim=0:{D:.6f}[m];"
        f"[m][v_key_m]sidechaincompress=threshold=0.025:ratio=6:attack=15:release=380[m_duck];"
        f"[2:a]aresample={SR},atrim=0:{D:.6f}[s];"
        f"[s][v_key_s]sidechaincompress=threshold=0.032:ratio=2.5:attack=6:release=260[s_duck];"
        f"[v_main][m_duck][s_duck]amix=inputs=3:normalize=0,"
        f"afade=t=out:st={D - 0.50:.3f}:d=0.50,"
        f"alimiter=limit=0.72:level=0:attack=3:release=50[out]"
    )
    run_ffmpeg([
        "-i", nar_48k, "-i", music_bed, "-i", sfx_path,
        "-filter_complex", graph, "-map", "[out]",
        "-t", f"{D:.6f}", "-ar", str(SR), "-c:a", "pcm_s16le", raw_mix,
    ])

    total_gain = 0.0
    src_in = raw_mix
    for attempt in range(3):
        meas = measure_ebur128(src_in, mono=False)
        gain_step = max(-10.0, min(10.0, -16.0 - meas.get("integrated_lufs", -16.0)))
        total_gain += gain_step
        lim = [0.64, 0.60, 0.56][attempt]
        tmp_out = audio_dir / f"S02E03-B-mix-pass{attempt}.wav"
        run_ffmpeg([
            "-i", src_in,
            "-af", f"volume={gain_step:.2f}dB,alimiter=limit={lim:.2f}:level=0:attack=3:release=40",
            "-ar", str(SR), "-c:a", "pcm_s16le", tmp_out,
        ])
        chk = measure_ebur128(tmp_out, mono=False)
        if abs(chk.get("integrated_lufs", -16.0) + 16.0) <= 0.22 and chk.get("true_peak_dbfs", 0.0) <= -2.1:
            tmp_out.replace(mix_path)
            break
        if attempt == 2:
            tmp_out.replace(mix_path)
        else:
            src_in = tmp_out
    for k in range(3):
        p = audio_dir / f"S02E03-B-mix-pass{k}.wav"
        if p.exists() and p != mix_path:
            p.unlink(missing_ok=True)
    raw_mix.unlink(missing_ok=True)
    return mix_path, nar_48k, music_bed, placed_log, music_info, anti_noise, total_gain, true_dur


# ---------------------------------------------------------------------------
# Stage 3: Progressive LUTs, Pixel-Semantic C1 Animation, Lighting & Camera
# ---------------------------------------------------------------------------
def build_color_lut(profile: str) -> np.ndarray:
    x = np.linspace(0.0, 1.0, 256, dtype=np.float32)

    def sc(v, st=0.16, g=1.0, lift=0.0):
        v = np.clip(v, 0.0, 1.0) ** g
        s = v - st * np.sin(2.0 * np.pi * v) / (2.0 * np.pi)
        return np.clip(lift + s * (1.0 - lift), 0.0, 1.0)

    if profile == "halahala_storm":
        b = sc(x * 1.01, 0.19, 1.04, 0.022) + 0.026 * (1.0 - x) ** 1.3
        g = sc(x * 0.93, 0.19, 1.06, 0.012)
        r = sc(x * 1.04, 0.19, 1.01, 0.014) + 0.032 * (x ** 1.55)
    elif profile == "venom_crimson":
        b = sc(x * 1.03, 0.21, 1.06, 0.024) + 0.034 * (1.0 - x) ** 1.25
        g = sc(x * 0.89, 0.21, 1.08, 0.008)
        r = sc(x * 1.06, 0.20, 1.00, 0.014) + 0.040 * (x ** 1.48)
    elif profile == "ash_dusk":
        b = sc(x * 1.00, 0.18, 1.08, 0.022) + 0.022 * (1.0 - x * 0.4)
        g = sc(x * 0.94, 0.18, 1.09, 0.014)
        r = sc(x * 0.93, 0.18, 1.09, 0.012) + 0.010 * (x ** 1.9)
    elif profile == "kailasa_slate":
        b = sc(x * 1.05, 0.17, 1.02, 0.022) + 0.036 * (1.0 - x * 0.35)
        g = sc(x * 1.00, 0.17, 1.02, 0.015) + 0.006 * (1.0 - x)
        r = sc(x * 0.95, 0.17, 1.03, 0.010) + 0.012 * (x ** 1.75)
    elif profile == "twilight_warmth":
        b = sc(x * 0.96, 0.16, 1.01, 0.018) + 0.018 * (1.0 - x) ** 1.5
        g = sc(x * 0.99, 0.16, 0.99, 0.013) + 0.012 * x * (1.0 - x)
        r = sc(x * 1.04, 0.16, 0.97, 0.012) + 0.030 * (x ** 1.42)
    elif profile == "dignified_dusk":
        b = sc(x * 1.03, 0.18, 1.03, 0.020) + 0.030 * (1.0 - x * 0.30)
        g = sc(x * 0.97, 0.18, 1.03, 0.013)
        r = sc(x * 0.99, 0.18, 1.01, 0.012) + 0.020 * (x ** 1.70)
    elif profile == "cosmic_sapphire":
        b = sc(x * 1.09, 0.19, 1.00, 0.024) + 0.044 * (1.0 - x * 0.25)
        g = sc(x * 1.00, 0.18, 1.02, 0.014) + 0.010 * x * (1.0 - x)
        r = sc(x * 0.92, 0.18, 1.04, 0.008) + 0.016 * (x ** 2.0)
    elif profile == "neelakantha_glow":
        b = sc(x * 1.10, 0.17, 0.98, 0.020) + 0.038 * (1.0 - x * 0.22)
        g = sc(x * 1.03, 0.16, 0.99, 0.014) + 0.020 * x * (1.0 - x)
        r = sc(x * 0.96, 0.16, 1.00, 0.010) + 0.022 * (x ** 1.65)
    elif profile == "storm_amber":
        b = sc(x * 0.98, 0.21, 1.05, 0.020) + 0.030 * (1.0 - x) ** 1.4
        g = sc(x * 0.93, 0.20, 1.05, 0.010) + 0.010 * x * (1.0 - x)
        r = sc(x * 1.07, 0.20, 0.99, 0.014) + 0.046 * (x ** 1.38)
    else:
        raise ValueError(f"Unknown LUT: {profile}")

    return np.stack([
        np.clip(b * 255.0, 0, 255).astype(np.uint8),
        np.clip(g * 255.0, 0, 255).astype(np.uint8),
        np.clip(r * 255.0, 0, 255).astype(np.uint8),
    ], axis=-1).reshape(256, 1, 3)


def make_mist_tile(rng: np.random.Generator, tw: int = 540, th: int = 480) -> np.ndarray:
    acc = np.zeros((th, tw), dtype=np.float32)
    for scale, weight in [(24, 0.50), (12, 0.30), (6, 0.20)]:
        grid = rng.random((th // scale, tw // scale), dtype=np.float32)
        up = cv2.resize(grid, (tw, th), interpolation=cv2.INTER_CUBIC)
        acc += weight * ndimage.gaussian_filter(up, sigma=scale * 0.65, mode="wrap")
    acc = (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)
    return np.clip((acc - 0.38) * 1.85, 0.0, 1.0)


def make_mote_bank(rng: np.random.Generator):
    mid = [{
        "x": rng.uniform(0, W), "y": rng.uniform(0, H),
        "vx": rng.uniform(10, 30), "vy": rng.uniform(-18, 12),
        "phase": rng.uniform(0, 2 * math.pi), "freq": rng.uniform(0.55, 1.65),
        "sway": rng.uniform(10, 26), "r": rng.uniform(1.8, 4.4),
        "b": rng.uniform(0.32, 0.85),
    } for _ in range(56)]
    fore = [{
        "x": rng.uniform(0, W), "y": rng.uniform(0, H),
        "vx": rng.uniform(22, 52), "vy": rng.uniform(-22, 12),
        "phase": rng.uniform(0, 2 * math.pi), "freq": rng.uniform(0.65, 1.5),
        "sway": rng.uniform(14, 34), "r": rng.uniform(4.8, 10.5),
        "b": rng.uniform(0.14, 0.30),
    } for _ in range(12)]
    return mid, fore


def make_vignette_scrim_u8() -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.58)
    ny = (yy - H * 0.45) / (H * 0.62)
    rad = np.sqrt(nx * nx + ny * ny)
    vig = 1.0 - 0.30 * np.clip((rad - 0.56) / 0.94, 0.0, 1.0) ** 1.8
    scrim = 1.0 - 0.25 * np.clip((yy - 1350.0) / 570.0, 0.0, 1.0) ** 1.4
    v = np.clip(np.round(vig * scrim * 255.0), 0, 255).astype(np.uint8)
    return cv2.merge([v, v, v])


def gmask(uu: np.ndarray, vv: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return np.exp(-0.5 * (((uu - cx) / max(rx, 1e-4)) ** 2 + ((vv - cy) / max(ry, 1e-4)) ** 2)).astype(np.float32)


class SemanticMythAnimator:
    """Pixel-mask-driven C1 cv2.remap animator — hugs actual painted smoke, ocean,
    crimson cloth, sky mist, and SH04's detected hovering violet cosmic orb!
    Zero unverified anatomical/face warps or throat-gripping effects."""

    def __init__(self, landmarks: dict):
        self.landmarks = landmarks
        v, u = np.mgrid[0:GRID_H, 0:GRID_W].astype(np.float32)
        self.u = u / (GRID_W - 1)
        self.v = v / (GRID_H - 1)
        self.base_x = (self.u * (OVR_W - 1)).astype(np.float32)
        self.base_y = (self.v * (OVR_H - 1)).astype(np.float32)
        self.wave_lr = self.u * 24.0 + self.v * 6.0
        self.wave_diag = self.u * 15.0 + self.v * 18.0
        self._mask_cache: OrderedDict[str, dict] = OrderedDict()

    def _build_masks(self, asset_key: str, img_ovr: np.ndarray) -> dict:
        small = cv2.resize(img_ovr, (GRID_W, GRID_H), interpolation=cv2.INTER_AREA)
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        h_ch, s_ch, v_ch = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
        lm = self.landmarks[asset_key]
        masks = {}

        if asset_key == "B-SH01":
            # Crimson-purple billowing Halahala smoke plume in upper sky band (v < 0.44)
            raw_smoke = ((((h_ch >= 120) & (h_ch <= 179)) | (h_ch <= 14)) & (s_ch > 35) & (v_ch > 32)).astype(np.float32)
            v_gate = np.clip((0.46 - self.v) / 0.10, 0.0, 1.0)
            masks["smoke"] = cv2.GaussianBlur(raw_smoke * v_gate, (0, 0), 7.5)
            # Churning ocean wave band (v=0.46..0.88), gentle swell attenuated near edges
            wave_v = np.clip((self.v - 0.45) / 0.06, 0.0, 1.0) * np.clip((0.90 - self.v) / 0.06, 0.0, 1.0)
            masks["waves"] = cv2.GaussianBlur(wave_v, (0, 0), 5.0)
            # Subtle collective tension breathing across retreating groups (very restrained!)
            dl = lm["retreat_zones"]["devas_left"]
            ar = lm["retreat_zones"]["asuras_right"]
            masks["crowd_l"] = gmask(self.u, self.v, dl[0], dl[1], dl[2] * 0.72, dl[3] * 0.65)
            masks["crowd_r"] = gmask(self.u, self.v, ar[0], ar[1], ar[2] * 0.72, ar[3] * 0.65)
        else:
            # Crimson saree / robe cloth ripple strictly on actual painted crimson pixels
            v0, v1 = lm["crimson_cloth_band"]
            raw_red = (((h_ch >= 164) | (h_ch <= 11)) & (s_ch > 85) & (v_ch > 50)).astype(np.float32)
            v_gate = np.clip((self.v - v0) / 0.05, 0.0, 1.0) * np.clip((v1 - self.v) / 0.05, 0.0, 1.0)
            masks["cloth"] = cv2.GaussianBlur(raw_red * v_gate, (0, 0), 3.6)

            # Soft drifting sky clouds / high snow haze in top sky band
            sv0, sv1 = lm["sky_band"]
            sky_gate = np.clip((sv1 - self.v) / 0.06, 0.0, 1.0)
            masks["sky_drift"] = sky_gate * np.clip((v_ch.astype(np.float32) - 55.0) / 140.0, 0.0, 1.0)

            # Restrained gentle breathing on torso regions (low amplitude, zero anatomical warp)
            masks["breaths"] = [
                gmask(self.u, self.v, z[0], z[1], z[2] * 0.75, z[3] * 0.70)
                for z in lm["breath_zones"].values()
            ]

            if "hair_zones" in lm:
                masks["hair"] = [
                    gmask(self.u, self.v, z[0], z[1], z[2] * 0.65, z[3] * 0.65)
                    for z in lm["hair_zones"].values()
                ]
            if "violet_orb" in lm:
                vo = lm["violet_orb"]
                x0, y0, x1, y1 = vo["bbox"]
                raw_vio = ((h_ch >= 118) & (h_ch <= 168) & (s_ch > 35) & (v_ch > 24)).astype(np.float32)
                box = ((self.u >= x0) & (self.u <= x1) & (self.v >= y0) & (self.v <= y1)).astype(np.float32)
                soft_ell = gmask(self.u, self.v, vo["u"], vo["v"], vo["rx"] * 0.92, vo["ry"] * 0.95)
                masks["orb"] = cv2.GaussianBlur(np.maximum(raw_vio * box, soft_ell * 0.45), (0, 0), 3.2)
                masks["orb_dx"] = (self.u - vo["u"]).astype(np.float32)
                masks["orb_dy"] = (self.v - vo["v"]).astype(np.float32)
        return masks

    def get_masks(self, asset_key: str, img_ovr: np.ndarray) -> dict:
        if asset_key in self._mask_cache:
            self._mask_cache.move_to_end(asset_key)
            return self._mask_cache[asset_key]
        m = self._build_masks(asset_key, img_ovr)
        self._mask_cache[asset_key] = m
        while len(self._mask_cache) > 2:
            self._mask_cache.popitem(last=False)
        return m

    def animate(self, asset_key: str, mode: str, img_ovr: np.ndarray, t: float) -> np.ndarray:
        m = self.get_masks(asset_key, img_ovr)
        dx = np.zeros((GRID_H, GRID_W), dtype=np.float32)
        dy = np.zeros((GRID_H, GRID_W), dtype=np.float32)

        if asset_key == "B-SH01":
            is_cliff = mode == "cliffhanger_ocean_storm"
            spd = 1.65 if is_cliff else 2.25
            sm = m["smoke"]
            # Billowing rising crimson-purple Halahala plume (artifact-free low-freq curl)
            dx += sm * (5.8 * np.sin(self.wave_lr * 0.42 - t * spd * 0.82) + 2.8 * np.cos(self.wave_diag * 0.65 - t * spd * 0.55))
            dy -= sm * (4.4 * (0.5 + 0.5 * np.sin(self.wave_diag * 0.55 - t * spd * 0.65)) + 1.4 * np.cos(self.u * 14.0 + t * 1.1))
            wv = m["waves"]
            # Gentle rolling churn across ocean surface
            dx += wv * (2.6 * np.sin(self.v * 34.0 - t * (3.1 if is_cliff else 3.8) + self.u * 9.0))
            dy += wv * (1.2 * np.cos(self.u * 20.0 - t * 2.6))
            # Subtle tense breath on foreground groups (tiny safe amplitude)
            dx += m["crowd_l"] * (0.8 * math.sin(t * 2.4))
            dy += m["crowd_l"] * (1.2 * math.sin(t * 2.8))
            dx -= m["crowd_r"] * (0.8 * math.sin(t * 2.2 + 0.7))
            dy += m["crowd_r"] * (1.2 * math.sin(t * 2.6 + 0.5))
        else:
            is_hush = mode == "cosmic_hush_cu"
            wind_amp = 0.65 if is_hush else (2.4 if asset_key == "B-SH03" else 1.8)
            cloth = m["cloth"]
            dx += cloth * (wind_amp * np.sin(self.wave_lr * 0.75 - t * 2.4))
            dy += cloth * (wind_amp * 0.45 * np.cos(self.wave_diag * 0.65 - t * 1.9))

            # Subtle drifting Kailasa snow/cloud wisps in upper sky
            sky_amp = 0.45 if is_hush else 2.2
            dx += m["sky_drift"] * (sky_amp * np.sin(self.v * 16.0 - t * 0.65))

            b_amp = 0.65 if is_hush else 1.55
            for bi, bm in enumerate(m["breaths"]):
                dy += bm * (b_amp * math.sin(t * 1.35 + bi * 0.9))

            if "hair" in m and not is_hush:
                for hi, hm in enumerate(m["hair"]):
                    dx += hm * (1.15 * np.sin(self.wave_diag * 0.9 - t * 2.1 + hi * 1.2))

            if "orb" in m:
                orb = m["orb"]
                # Gentle supernatural swirling curl strictly inside painted violet cloud orb!
                ang = (0.95 if is_hush else 2.15) * math.sin(t * (1.1 if is_hush else 1.85))
                ox, oy = m["orb_dx"], m["orb_dy"]
                # Tangential swirl + subtle breathing pulse
                pulse = 1.0 + 0.14 * math.sin(t * 2.4)
                dx += orb * (-oy * 48.0 * ang * 0.65 + 1.8 * np.sin(t * 3.1 + self.v * 28.0))
                dy += orb * (ox * 48.0 * ang * 0.40 - 1.2 * pulse * np.cos(t * 2.6 + self.u * 26.0))

        mx = cv2.resize(self.base_x + dx, (OVR_W, OVR_H), interpolation=cv2.INTER_LINEAR)
        my = cv2.resize(self.base_y + dy, (OVR_W, OVR_H), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(img_ovr, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def get_camera_spec(mode: str, u: float, t: float) -> dict:
    eu = ease_in_out(u)
    eout = ease_out(u)
    zoom, cx, cy, angle = 1.04, 0.50, 0.46, 0.0
    dx, dy = 1.2 * math.sin(t * 0.58) + 0.5 * math.cos(t * 1.1), 0.9 * math.cos(t * 0.46)
    bloom_k = 0.20
    warm_bloom = True
    mist_tint = (128, 128, 148)
    mist_alpha = 0.14
    mist_band = (0.36, 0.28)
    mote_mode = "ash"
    mote_speed = 0.95
    mote_strength = 0.85
    shaft_cfg = None
    plume_glow = 0.0
    orb_glow = 0.0
    aura_gain = 0.0
    sat_mult = 1.0
    exposure = 1.0

    if mode == "halahala_eruption_wide":
        zoom, cx, cy = 1.02 + 0.07 * eu, 0.50, 0.45 - 0.03 * eu
        bloom_k, warm_bloom, plume_glow = 0.24, False, 0.52
        mist_tint, mist_alpha, mist_band = (132, 96, 152), 0.20, (0.30, 0.24)
        mote_mode, mote_speed, mote_strength = "ember_ash", 1.55, 1.10
        dt = t - 0.2
        if 0.0 <= dt < 1.0:
            amp = math.exp(-dt * 4.5) * 4.5
            dx += amp * math.sin(dt * 34.0)
            dy += amp * 0.7 * math.cos(dt * 28.0)
    elif mode == "vasuki_cloud_cu":
        zoom, cx, cy = 1.12 + 0.08 * eu, 0.48 + 0.04 * eu, 0.46 - 0.08 * eu
        bloom_k, warm_bloom, plume_glow = 0.24, False, 0.65
        mist_tint, mist_alpha, mist_band = (130, 88, 158), 0.22, (0.32, 0.24)
        mote_mode, mote_speed, mote_strength = "ember_ash", 1.75, 1.15
        dt = t - 8.42
        if 0.0 <= dt < 0.85:
            amp = math.exp(-dt * 5.2) * 8.0
            dx += amp * math.sin(dt * 40.0)
            dy += amp * 0.75 * math.cos(dt * 35.0)
    elif mode == "poison_billow_push":
        zoom, cx, cy = 1.18 + 0.10 * eu, 0.54 + 0.02 * eu, 0.34 - 0.06 * eu
        angle = 0.35 * eu
        bloom_k, warm_bloom, plume_glow = 0.26, False, 0.82
        mist_tint, mist_alpha, mist_band = (128, 76, 156), 0.26, (0.28, 0.26)
        mote_mode, mote_speed, mote_strength = "ember_ash", 2.0, 1.25
    elif mode == "retreat_dark_pull":
        zoom, cx, cy = 1.18 - 0.15 * eu, 0.46 + 0.04 * eu, 0.56 - 0.14 * eu
        bloom_k, warm_bloom, plume_glow = 0.18, False, 0.42 * (1.0 - 0.65 * eu)
        mist_tint, mist_alpha, mist_band = (118, 98, 128), 0.22, (0.36, 0.30)
        mote_mode, mote_speed, mote_strength = "ash", 1.25, 0.90
        sat_mult = 0.94 - 0.18 * eu
        exposure = 0.98 - 0.10 * eu
    elif mode == "kailasa_doorway_reveal":
        zoom, cx, cy = 1.02 + 0.08 * eu, 0.50, 0.46 - 0.02 * eu
        bloom_k, warm_bloom = 0.22, False
        shaft_cfg = ((0.18, 0.04), math.radians(56), 0.14, (195, 214, 240))
        mist_tint, mist_alpha, mist_band = (176, 184, 198), 0.18, (0.24, 0.20)
        mote_mode, mote_speed, mote_strength = "snow_motes", 0.75, 0.95
    elif mode == "pleading_assembly_cu":
        zoom, cx, cy = 1.10 + 0.12 * eu, 0.52 - 0.03 * eu, 0.50 - 0.04 * eu
        bloom_k, warm_bloom = 0.20, False
        mist_tint, mist_alpha, mist_band = (165, 174, 190), 0.16, (0.28, 0.24)
        mote_mode, mote_speed, mote_strength = "snow_motes", 0.55, 0.85
        dx *= 0.55; dy *= 0.55
    elif mode == "terrace_two_shot":
        zoom, cx, cy = 1.02 + 0.06 * eu, 0.50, 0.46 - 0.02 * eu
        bloom_k, warm_bloom = 0.22, True
        shaft_cfg = ((0.84, 0.06), math.radians(126), 0.14, (182, 210, 242))
        mist_tint, mist_alpha, mist_band = (174, 172, 184), 0.14, (0.24, 0.20)
        mote_mode, mote_speed, mote_strength = "snow_motes", 0.48, 0.85
        dx *= 0.45; dy *= 0.45
    elif mode == "shiva_compassion_cu":
        zoom, cx, cy = 1.12 + 0.12 * eu, 0.38 + 0.03 * eu, 0.42 - 0.02 * eu
        bloom_k, warm_bloom = 0.24, True
        mist_tint, mist_alpha, mist_band = (176, 170, 178), 0.12, (0.26, 0.22)
        mote_mode, mote_speed, mote_strength = "warm_motes", 0.38, 0.78
        dx *= 0.35; dy *= 0.35
    elif mode == "parvati_resolve_cu":
        zoom, cx, cy = 1.12 + 0.12 * eu, 0.62 - 0.02 * eu, 0.43 - 0.02 * eu
        bloom_k, warm_bloom = 0.24, True
        mist_tint, mist_alpha, mist_band = (172, 168, 184), 0.13, (0.26, 0.22)
        mote_mode, mote_speed, mote_strength = "warm_motes", 0.34, 0.78
        dx *= 0.30; dy *= 0.30
    elif mode == "palm_cloud_miracle":
        zoom, cx, cy = 1.06 + 0.12 * eu, 0.50 - 0.02 * eu, 0.41 - 0.04 * eu
        bloom_k, warm_bloom = 0.28, False
        orb_glow = 0.55 + 0.45 * eu
        aura_gain = 0.42 * eu
        shaft_cfg = ((0.76, 0.04), math.radians(118), 0.18, (220, 198, 255))
        mist_tint, mist_alpha, mist_band = (166, 148, 206), 0.16, (0.28, 0.22)
        mote_mode, mote_speed, mote_strength = "cosmic_motes", 0.42, 1.05
        dx *= 0.30; dy *= 0.30
    elif mode == "cosmic_hush_cu":
        zoom, cx, cy = 1.22 + 0.08 * eu, 0.50, 0.38 - 0.02 * eu
        bloom_k, warm_bloom = 0.30, False
        orb_glow = 0.85 * (1.0 - 0.45 * eu)
        aura_gain = 0.68
        mist_tint, mist_alpha, mist_band = (176, 166, 224), 0.14, (0.30, 0.22)
        mote_mode, mote_speed, mote_strength = "cosmic_motes", 0.18, 0.85
        dx *= 0.18; dy *= 0.18
    elif mode == "neelakantha_grace_wide":
        zoom, cx, cy = 1.18 - 0.15 * eu, 0.50, 0.38 + 0.06 * eu
        bloom_k, warm_bloom = 0.28, False
        orb_glow = 0.22 * (1.0 - eu)
        aura_gain = 0.62
        shaft_cfg = ((0.64, 0.05), math.radians(108), 0.16, (255, 222, 180))
        mist_tint, mist_alpha, mist_band = (210, 192, 166), 0.14, (0.26, 0.24)
        mote_mode, mote_speed, mote_strength = "cosmic_motes", 0.32, 0.92
        dx *= 0.28; dy *= 0.28
    elif mode == "cliffhanger_ocean_storm":
        zoom, cx, cy = 1.16 - 0.13 * eout, 0.52 - 0.02 * eu, 0.44 + 0.02 * eu
        bloom_k, warm_bloom, plume_glow = 0.24, True, 0.48
        mist_tint, mist_alpha, mist_band = (96, 118, 178), 0.20, (0.34, 0.26)
        mote_mode, mote_speed, mote_strength = "ember_ash", 1.35, 0.95
        exposure = 0.98 - 0.08 * eu
        # Subtle pulse right as cliffhanger line drops after 2.0s breath (~146.94s)
        dt = t - 146.94
        if 0.0 <= dt < 0.75:
            amp = math.exp(-dt * 5.0) * 5.5
            dx += amp * math.sin(dt * 36.0)
            dy += amp * 0.7 * math.cos(dt * 30.0)
    else:
        raise ValueError(f"Unknown mode: {mode}")

    zoom = max(1.02, min(1.38, zoom))
    return {
        "zoom": zoom, "cx": cx, "cy": cy, "angle": angle, "dx": dx, "dy": dy,
        "bloom_k": bloom_k, "warm_bloom": warm_bloom, "mist_tint": mist_tint,
        "mist_alpha": mist_alpha, "mist_band": mist_band, "mote_mode": mote_mode,
        "mote_speed": mote_speed, "mote_strength": mote_strength,
        "shaft_cfg": shaft_cfg, "plume_glow": plume_glow, "orb_glow": orb_glow,
        "aura_gain": aura_gain, "sat_mult": sat_mult, "exposure": exposure,
    }


def warp_camera(img: np.ndarray, zoom: float, cx: float, cy: float,
                angle_deg: float = 0.0, dx_px: float = 0.0, dy_px: float = 0.0) -> np.ndarray:
    sh, sw = img.shape[:2]
    eff = (W / sw) * zoom
    hw, hh, pad = (W * 0.5) / eff, (H * 0.5) / eff, 18.0 / eff
    sx = float(np.clip(cx * sw + dx_px / eff, hw + pad, sw - hw - pad))
    sy = float(np.clip(cy * sh + dy_px / eff, hh + pad, sh - hh - pad))
    M = cv2.getRotationMatrix2D((sx, sy), angle_deg, eff)
    M[0, 2] += (W * 0.5) - sx
    M[1, 2] += (H * 0.5) - sy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def map_norm_to_screen(nx: float, ny: float, zoom: float, cx: float, cy: float,
                       angle_deg: float = 0.0, dx_px: float = 0.0, dy_px: float = 0.0) -> tuple[float, float]:
    sw, sh = OVR_W, OVR_H
    eff = (W / sw) * zoom
    hw, hh, pad = (W * 0.5) / eff, (H * 0.5) / eff, 18.0 / eff
    ocx = float(np.clip(cx * sw + dx_px / eff, hw + pad, sw - hw - pad))
    ocy = float(np.clip(cy * sh + dy_px / eff, hh + pad, sh - hh - pad))
    px, py = nx * sw - ocx, ny * sh - ocy
    rad = math.radians(-angle_deg)
    rx = px * math.cos(rad) - py * math.sin(rad)
    ry = px * math.sin(rad) + py * math.cos(rad)
    return W * 0.5 + rx * eff, H * 0.5 + ry * eff


def compute_bloom_small(small_f: np.ndarray, intensity: float, warm_only: bool = True) -> np.ndarray | None:
    if intensity <= 0.01:
        return None
    b, g, r = small_f[:, :, 0], small_f[:, :, 1], small_f[:, :, 2]
    lum = 0.114 * b + 0.587 * g + 0.299 * r
    if warm_only:
        mask = np.clip((lum - 148.0) / 80.0, 0.0, 1.0) * np.clip((r - b - 6.0) / 52.0, 0.0, 1.0)
    else:
        mask = np.clip((lum - 160.0) / 78.0, 0.0, 1.0)
    src = small_f * mask[:, :, None]
    return (cv2.GaussianBlur(src, (0, 0), 7.0) * 0.62 + cv2.GaussianBlur(src, (0, 0), 19.0) * 0.78) * intensity


def compute_sun_shafts_small(origin_xy: tuple[float, float], angle_rad: float,
                             strength: float, color_bgr: tuple[float, float, float], t: float) -> np.ndarray | None:
    if strength <= 0.01:
        return None
    ox, oy = origin_xy[0] * LIGHT_W, origin_xy[1] * LIGHT_H
    dx, dy = XX_S - ox, YY_S - oy
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    along = dx * ca + dy * sa
    perp = -dx * sa + dy * ca
    fan = np.arctan2(perp, np.maximum(along, 20.0))
    rays = (0.5 + 0.5 * np.sin(fan * 13.0 + t * 0.22)) ** 3.0
    rays += 0.55 * (0.5 + 0.5 * np.sin(fan * 21.0 - t * 0.16)) ** 4.0
    falloff = np.exp(-np.maximum(along, 0.0) / 290.0) * np.clip(along / 32.0, 0.0, 1.0)
    beam = rays * falloff * np.exp(-((fan / 0.58) ** 2)) * strength
    return beam[:, :, None] * np.array(color_bgr, dtype=np.float32)[None, None, :]


def blend_lut(frame: np.ndarray, lut_a: np.ndarray, lut_b: np.ndarray, w: float) -> np.ndarray:
    if w <= 0.01:
        return cv2.LUT(frame, lut_a)
    if w >= 0.99:
        return cv2.LUT(frame, lut_b)
    return cv2.addWeighted(cv2.LUT(frame, lut_a), 1.0 - w, cv2.LUT(frame, lut_b), w, 0.0)


def h_motion_blur(frame: np.ndarray, ksize: int) -> np.ndarray:
    if ksize < 3:
        return frame
    ksize = ksize if ksize % 2 == 1 else ksize + 1
    return cv2.blur(frame, (ksize, 1))


def render_scene_frame(scene: dict, img_ovr: np.ndarray, lm: dict, u: float, t: float,
                       animator: SemanticMythAnimator, luts: dict, mist_tile: np.ndarray,
                       mid_pts: list, fore_pts: list, vig_u8: np.ndarray,
                       grain_bank: list, frame_idx: int) -> np.ndarray:
    asset_key = scene["asset"]
    mode = scene["mode"]
    cam = get_camera_spec(mode, u, t)
    zoom, cx, cy, angle, dx, dy = cam["zoom"], cam["cx"], cam["cy"], cam["angle"], cam["dx"], cam["dy"]

    anim_ovr = animator.animate(asset_key, mode, img_ovr, t)
    frame = warp_camera(anim_ovr, zoom, cx, cy, angle_deg=angle, dx_px=dx, dy_px=dy)
    if zoom >= 1.24:
        blurred = cv2.GaussianBlur(frame, (0, 0), 1.0)
        frame = cv2.addWeighted(frame, 1.18, blurred, -0.18, 0)

    w_lut = 0.0 if scene["lut_mix"] == "const0" else ease_in_out(u)
    frame = blend_lut(frame, luts[scene["lut_a"]], luts[scene["lut_b"]], w_lut)

    if abs(cam["sat_mult"] - 1.0) > 0.01:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        s_lut = np.clip(np.arange(256, dtype=np.float32) * cam["sat_mult"], 0, 255).astype(np.uint8)
        hsv[:, :, 1] = cv2.LUT(hsv[:, :, 1], s_lut)
        frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    if abs(cam["exposure"] - 1.0) > 0.01:
        frame = cv2.convertScaleAbs(frame, alpha=cam["exposure"], beta=0.0)

    small_f = cv2.resize(frame, (LIGHT_W, LIGHT_H), interpolation=cv2.INTER_AREA).astype(np.float32)
    add_s = compute_bloom_small(small_f, cam["bloom_k"], warm_only=cam["warm_bloom"])
    if add_s is None:
        add_s = np.zeros((LIGHT_H, LIGHT_W, 3), dtype=np.float32)

    # Crimson-violet pulsing glow strictly around the upper Halahala smoke plume (B-SH01)
    pc = lm.get("plume_core")
    if pc and cam["plume_glow"] > 0.01:
        px, py = map_norm_to_screen(pc["u"], pc["v"], zoom, cx, cy, angle, dx, dy)
        rx_s = pc["rx"] * zoom * LIGHT_W
        ry_s = pc["ry"] * zoom * LIGHT_H
        d2 = ((XX_S - px * 0.25) / max(rx_s, 10.0)) ** 2 + ((YY_S - py * 0.25) / max(ry_s, 10.0)) ** 2
        pulse = 0.84 + 0.16 * math.sin(t * 2.1)
        col = np.array([128.0, 56.0, 178.0], dtype=np.float32) if mode != "cliffhanger_ocean_storm" else np.array([58.0, 104.0, 198.0], dtype=np.float32)
        add_s += (np.exp(-d2 * 1.45) * 0.22 * cam["plume_glow"] * pulse)[:, :, None] * col[None, None, :]

    # Supernatural pulsing violet-sapphire halo around SH04's exact detected floating cloud orb
    vo = lm.get("violet_orb")
    if vo and (cam["orb_glow"] > 0.01 or cam["aura_gain"] > 0.01):
        ox, oy = map_norm_to_screen(vo["u"], vo["v"], zoom, cx, cy, angle, dx, dy)
        if cam["orb_glow"] > 0.01:
            rx_s = vo["rx"] * zoom * LIGHT_W * 1.15
            ry_s = vo["ry"] * zoom * LIGHT_H * 1.35
            d2 = ((XX_S - ox * 0.25) / max(rx_s, 8.0)) ** 2 + ((YY_S - oy * 0.25) / max(ry_s, 8.0)) ** 2
            pulse = 0.82 + 0.18 * math.sin(t * 2.4)
            add_s += (np.exp(-d2 * 1.35) * 0.42 * cam["orb_glow"] * pulse)[:, :, None] * np.array([228.0, 118.0, 172.0], dtype=np.float32)[None, None, :]
        if cam["aura_gain"] > 0.01:
            # Wide serene sapphire-cyan Neelakantha radiance radiating into the sky above Shiva & orb
            rx_s = 0.28 * zoom * LIGHT_W
            ry_s = 0.22 * zoom * LIGHT_H
            d2 = ((XX_S - ox * 0.25) / max(rx_s, 14.0)) ** 2 + ((YY_S - (oy - 95.0) * 0.25) / max(ry_s, 14.0)) ** 2
            pulse = 0.90 + 0.10 * math.sin(t * 1.4)
            add_s += (np.exp(-d2 * 1.25) * 0.26 * cam["aura_gain"] * pulse)[:, :, None] * np.array([248.0, 198.0, 108.0], dtype=np.float32)[None, None, :]

    if cam["shaft_cfg"] is not None:
        sc = cam["shaft_cfg"]
        beams = compute_sun_shafts_small(sc[0], sc[1], sc[2], sc[3], t)
        if beams is not None:
            add_s += beams * (1.0 - small_f * (0.14 / 255.0))

    th, tw = mist_tile.shape
    m_scroll = 28.0 if asset_key == "B-SH01" else (8.0 if mode == "cosmic_hush_cu" else 14.0)
    scrolled = np.roll(np.roll(mist_tile, -int(t * m_scroll) % tw, axis=1), -int(t * (-2.0)) % th, axis=0)
    sm_s = cv2.resize(scrolled, (LIGHT_W, LIGHT_H), interpolation=cv2.INTER_LINEAR)
    bc, bw = cam["mist_band"]
    sm_s *= np.exp(-((YY_NORM_S - bc) / bw) ** 2) * 1.32 * cam["mist_alpha"]
    add_s += (sm_s[:, :, None] * np.array(cam["mist_tint"], dtype=np.float32)[None, None, :]) * (1.0 - small_f / 255.0)

    m_mode, m_spd, m_str = cam["mote_mode"], cam["mote_speed"], cam["mote_strength"]
    p_canvas = np.zeros((LIGHT_H, LIGHT_W, 3), dtype=np.uint8)
    for bank, rad_scale, base_p in ((mid_pts, 0.34, 0.46), (fore_pts, 0.36, 0.30)):
        for pt in bank:
            px = (pt["x"] + t * pt["vx"] * m_spd + pt["sway"] * math.sin(t * pt["freq"] * max(0.2, m_spd) + pt["phase"])) % W
            py = (pt["y"] + t * pt["vy"] * m_spd) % H
            pulse = (base_p + 0.42 * (0.5 + 0.5 * math.sin(t * 2.2 + pt["phase"]))) * pt["b"] * m_str
            if m_mode == "ember_ash":
                col = (int(min(255, 138 * pulse)), int(min(255, 92 * pulse)), int(min(255, 224 * pulse)))
            elif m_mode == "cosmic_motes":
                col = (int(min(255, 240 * pulse)), int(min(255, 186 * pulse)), int(min(255, 148 * pulse)))
            elif m_mode == "snow_motes":
                col = (int(min(255, 228 * pulse)), int(min(255, 218 * pulse)), int(min(255, 212 * pulse)))
            elif m_mode == "warm_motes":
                col = (int(min(255, 152 * pulse)), int(min(255, 198 * pulse)), int(min(255, 242 * pulse)))
            else:
                col = (int(min(255, 158 * pulse)), int(min(255, 146 * pulse)), int(min(255, 166 * pulse)))
            cv2.circle(p_canvas, (int(px * 0.25), int(py * 0.25)), max(1, int(pt["r"] * rad_scale)), col, -1, cv2.LINE_AA)
    p_canvas = cv2.GaussianBlur(p_canvas, (0, 0), sigmaX=1.1).astype(np.float32)
    add_s += p_canvas * (1.0 - small_f / 255.0)

    add_u8 = cv2.resize(np.clip(add_s, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    frame = cv2.add(frame, add_u8)

    frame = cv2.multiply(frame, vig_u8, scale=1.0 / 255.0)
    gpos, gneg = grain_bank[frame_idx % len(grain_bank)]
    frame = cv2.add(frame, gpos)
    frame = cv2.subtract(frame, gneg)
    return frame


class RenderContext:
    def __init__(self, timeline: dict, landmarks: dict):
        self.landmarks = landmarks
        self.animator = SemanticMythAnimator(landmarks)
        lut_names = sorted({s["lut_a"] for s in timeline["scenes"]} | {s["lut_b"] for s in timeline["scenes"]})
        self.luts = {k: build_color_lut(k) for k in lut_names}
        rng = np.random.default_rng(20302)
        self.mist_tile = make_mist_tile(rng)
        self.mid_pts, self.fore_pts = make_mote_bank(rng)
        self.vig_u8 = make_vignette_scrim_u8()
        self.grain_bank = []
        for _ in range(8):
            g = rng.normal(0.0, 2.0, (H, W))
            gp = np.clip(np.round(g), 0, 127).astype(np.uint8)
            gn = np.clip(np.round(-g), 0, 127).astype(np.uint8)
            self.grain_bank.append((cv2.merge([gp, gp, gp]), cv2.merge([gn, gn, gn])))
        self._cache: OrderedDict[str, np.ndarray] = OrderedDict()

    def get_img(self, asset_key: str) -> np.ndarray:
        if asset_key in self._cache:
            self._cache.move_to_end(asset_key)
            return self._cache[asset_key]
        img = load_overscan_bgr(asset_key)
        self._cache[asset_key] = img
        while len(self._cache) > 2:
            self._cache.popitem(last=False)
        return img


def compose_frame(f_idx: int, scenes: list, D: float, ctx: RenderContext) -> np.ndarray:
    t = f_idx / float(FPS)

    def get_scene(idx: int) -> np.ndarray:
        s = scenes[idx]
        u = max(0.0, min(1.0, (t - s["start"]) / max(s["duration"], 1e-6)))
        return render_scene_frame(
            s, ctx.get_img(s["asset"]), ctx.landmarks[s["asset"]], u, t,
            ctx.animator, ctx.luts, ctx.mist_tile, ctx.mid_pts, ctx.fore_pts,
            ctx.vig_u8, ctx.grain_bank, f_idx,
        )

    sc_idx = 0
    for i in range(len(scenes)):
        if t >= scenes[i]["start"]:
            sc_idx = i
    frame = get_scene(sc_idx)

    for i in range(1, len(scenes)):
        mode = scenes[i].get("transition_in", "none")
        dur = float(scenes[i].get("tr_dur", 0.0))
        if mode == "none" or dur <= 0.0:
            continue
        bt = float(scenes[i]["start"])
        hw = dur * 0.5
        if not (bt - hw <= t <= bt + hw):
            continue
        w = ease_in_out((t - (bt - hw)) / dur)
        bell = math.sin(w * math.pi)
        if mode == "soft_dissolve":
            frame = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
        elif mode == "light_dissolve":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            glow = np.full_like(blend, (222, 184, 212))
            frame = cv2.addWeighted(blend, 1.0 - 0.24 * bell, glow, 0.24 * bell, 0.0)
        elif mode == "exhale_dissolve":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            frame = cv2.convertScaleAbs(blend, alpha=1.0 - 0.18 * bell, beta=0.0)
        elif mode == "shadow_dip":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            frame = cv2.convertScaleAbs(blend, alpha=1.0 - 0.56 * bell, beta=0.0)
        elif mode == "wind_sweep":
            k = int(1 + 22 * bell)
            fa = h_motion_blur(get_scene(i - 1), k)
            fb = h_motion_blur(get_scene(i), k)
            blend = cv2.addWeighted(fa, 1.0 - w, fb, w, 0.0)
            haze = np.full_like(blend, (148, 122, 168))
            frame = cv2.addWeighted(blend, 1.0 - 0.16 * bell, haze, 0.16 * bell, 0.0)
        elif mode == "mist_dissolve":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            mist = np.full_like(blend, (162, 152, 168))
            frame = cv2.addWeighted(blend, 1.0 - 0.24 * bell, mist, 0.24 * bell, 0.0)
        elif mode == "sharp_cut":
            frame = cv2.convertScaleAbs(frame, alpha=1.0 - 0.18 * bell, beta=0.0)

    if t < 0.45:
        frame = cv2.convertScaleAbs(frame, alpha=ease_out(t / 0.45), beta=0.0)
    elif t > D - 1.50:
        frame = cv2.convertScaleAbs(frame, alpha=ease_in_out(max(0.0, (D - t) / 1.50)), beta=0.0)
    return frame


def render_picture(timeline: dict, landmarks: dict) -> Path:
    scenes = timeline["scenes"]
    D = float(timeline["duration"])
    total_frames = int(timeline["total_frames"])
    out_pic = PART_DIR / "exports/S02E03-B-picture-master.mp4"
    out_pic.parent.mkdir(parents=True, exist_ok=True)
    ctx = RenderContext(timeline, landmarks)

    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "bgr24",
        "-video_size", f"{W}x{H}", "-framerate", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf", "19",
        "-g", str(FPS), "-keyint_min", str(FPS), "-sc_threshold", "0",
        "-pix_fmt", "yuv420p", "-video_track_timescale", "24000",
        "-movflags", "+faststart",
        str(out_pic),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None and proc.stderr is not None
    for f_idx in range(total_frames):
        proc.stdin.write(compose_frame(f_idx, scenes, D, ctx).tobytes())
        if (f_idx + 1) % 300 == 0 or f_idx + 1 == total_frames:
            print(f"[S02E03-B] Rendered {f_idx + 1}/{total_frames} frames ({(f_idx + 1) / total_frames * 100:.1f}%)", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    if proc.wait() != 0:
        raise RuntimeError(f"picture render failed:\n{err}")
    del ctx
    gc.collect()
    return out_pic


# ---------------------------------------------------------------------------
# Cover Thumbnail
# ---------------------------------------------------------------------------
def make_cover(timeline: dict, landmarks: dict) -> Path:
    src = (EP_DIR / timeline["cover_base_image"]).resolve()
    im = ImageOps.fit(Image.open(src), (W, H), method=Image.Resampling.LANCZOS)
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    sf = cv2.resize(bgr, (LIGHT_W, LIGHT_H), interpolation=cv2.INTER_AREA).astype(np.float32)
    glow = compute_bloom_small(sf, 0.24, warm_only=False)
    if glow is None:
        glow = np.zeros((LIGHT_H, LIGHT_W, 3), dtype=np.float32)
    # Subtle luminous violet halo around SH04's floating cosmic cloud orb
    vo = landmarks["B-SH04"]["violet_orb"]
    ox, oy = vo["u"] * LIGHT_W, vo["v"] * LIGHT_H
    d2 = ((XX_S - ox) / (vo["rx"] * LIGHT_W * 1.35)) ** 2 + ((YY_S - oy) / (vo["ry"] * LIGHT_H * 1.65)) ** 2
    glow += (np.exp(-d2 * 1.3) * 58.0)[:, :, None] * np.array([1.0, 0.45, 0.78], dtype=np.float32)[None, None, :]
    bgr = cv2.add(bgr, cv2.resize(np.clip(glow, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR))
    bgr = cv2.LUT(bgr, build_color_lut("cosmic_sapphire"))

    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(H):
        if y < 330:
            # Extra crisp dark scrim for bright snowy peak at top-right
            d.line((0, y, W, y), fill=(8, 12, 18, int(228 * (1.0 - y / 330.0) ** 1.22)))
        if y >= 1160:
            d.line((0, y, W, y), fill=(8, 12, 18, int(236 * (y - 1160) / (H - 1160))))

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    f_br = ImageFont.truetype(BOLD_PATH, 38)
    f_cd = ImageFont.truetype(LATIN_PATH, 24)
    sd.text((76, 70), "കഥാനേരം", font=f_br, fill=(0, 0, 0, 232))
    sd.text((W - 84, 85), timeline["code_label"], font=f_cd, anchor="ra", fill=(0, 0, 0, 236))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=4.2))
    ov = Image.alpha_composite(ov, sh)

    d = ImageDraw.Draw(ov)
    d.text((76, 68), "കഥാനേരം", font=f_br, fill="#EEE5D6")
    d.text((W - 84, 83), timeline["code_label"], font=f_cd, anchor="ra", fill="#E2C78E")
    d.line((76, 142, W - 84, 142), fill=(184, 148, 80, 178), width=2)

    title_txt = timeline["cover_title"]
    t_size = 86
    while t_size > 54 and ImageFont.truetype(BOLD_PATH, t_size).getlength(title_txt) > 920:
        t_size -= 4
    d.text((80, 1408), title_txt, font=ImageFont.truetype(BOLD_PATH, t_size), fill="#F6F0E4")

    sub_txt = timeline["cover_subtitle"]
    s_size = 34
    while s_size > 24 and ImageFont.truetype(FONT_PATH, s_size).getlength(sub_txt) > 920:
        s_size -= 2
    d.text((80, 1546), sub_txt, font=ImageFont.truetype(FONT_PATH, s_size), fill="#E6D6B7")

    ml_meta = ImageFont.truetype(FONT_PATH, 30)
    lat_meta = ImageFont.truetype(LATIN_PATH, 28)
    next_x = draw_mixed_text(d, (80, 1656), timeline["cover_meta_ml"], ml_meta, lat_meta, "#D4BB87", y_lat_offset=4)
    d.text((next_x, 1660), timeline["cover_meta_lat"], font=lat_meta, fill="#D4BB87")

    out = PART_DIR / "exports/S02E03-B-cover.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(im, ov).convert("RGB").save(out, quality=94)
    return out


# ---------------------------------------------------------------------------
# Stage 5: Waveform Proofs, QA Frames, Contact Sheet & Validation
# ---------------------------------------------------------------------------
def make_waveform_proofs(nar_48k: Path, mix_wav: Path, placed_log: list) -> list:
    proof_dir = PART_DIR / "review/sfx-proof"
    proof_dir.mkdir(parents=True, exist_ok=True)
    voice = decode_audio_ffmpeg(nar_48k, channels=1, sr=SR)
    mix = decode_audio_ffmpeg(mix_wav, channels=1, sr=SR)

    cw, ch = 960, 260
    fnt = ImageFont.truetype(LATIN_PATH, 16)
    summary = []
    for k, cue in enumerate(placed_log[:5], 1):
        ts = float(cue["anchor_sec"])
        label = f"{k:02d}_{cue['id']}"
        w0 = max(0, int((ts - 1.2) * SR))
        w1 = min(len(mix), int((ts + 1.8) * SR))
        mv = mix[w0:w1]
        vv = voice[w0:min(len(voice), w1)]
        im = Image.new("RGB", (cw, ch), (16, 20, 24))
        d = ImageDraw.Draw(im)
        d.line((0, ch // 2, cw, ch // 2), fill=(52, 60, 68), width=1)
        step = max(1, len(mv) // cw)
        for x in range(cw):
            s = mv[x * step:(x + 1) * step]
            if len(s):
                hh = int(min(1.0, float(np.max(np.abs(s)))) * (ch * 0.44))
                d.line((x, ch // 2 - hh, x, ch // 2 + hh), fill=(235, 168, 72), width=1)
        for x in range(cw):
            if x * step >= len(vv):
                break
            s = vv[x * step:min(len(vv), (x + 1) * step)]
            if len(s):
                hh = int(min(1.0, float(np.max(np.abs(s)))) * (ch * 0.40))
                d.line((x, ch // 2 - hh, x, ch // 2 + hh), fill=(95, 195, 225), width=1)
        ax = int((ts - w0 / SR) / max((w1 - w0) / SR, 1e-6) * cw)
        d.line((ax, 0, ax, ch), fill=(255, 85, 85), width=2)
        d.text((12, 10), f"{label} @ {ts:.2f}s  |  amber=mix, cyan=narration, red=cue", font=fnt, fill=(240, 235, 225))
        im.save(proof_dir / f"{label}.png")
        summary.append({
            "label": label,
            "timestamp_sec": ts,
            "window_peak_dbfs": round(20.0 * math.log10(max(float(np.max(np.abs(mv))), 1e-6)), 2),
        })
    del voice, mix
    gc.collect()
    return summary


def export_qa_and_validate(timeline: dict, nar_48k: Path, mix_wav: Path, music_bed: Path,
                           placed_log: list, music_info: dict, anti_noise: dict,
                           gain_adj: float, true_dur: float, cap_stats: dict) -> dict:
    exports = PART_DIR / "exports"
    cap_mp4 = exports / "S02E03-B-captioned.mp4"
    clean_mp4 = exports / "S02E03-B-clean.mp4"
    pic_mp4 = exports / "S02E03-B-picture-master.mp4"
    cover_jpg = exports / "S02E03-B-cover.jpg"
    srt_p = exports / "S02E03-B-malayalam.srt"
    vtt_p = exports / "S02E03-B-malayalam.vtt"
    voice_orig = PART_DIR / timeline["narration_file"]

    for mp4 in (pic_mp4, clean_mp4, cap_mp4):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "null", "-"],
                           capture_output=True, text=True)
        if r.returncode != 0 or r.stderr.strip():
            raise RuntimeError(f"Decode error in {mp4.name}: {r.stderr}")

    review_dir = PART_DIR / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    scenes = timeline["scenes"]
    tiles = []
    for idx, s in enumerate(scenes, 1):
        ts = (s["start"] + s["end"]) * 0.5
        out = review_dir / f"qa-{idx:02d}_{s['id']}.png"
        run_ffmpeg(["-ss", f"{ts:.2f}", "-i", cap_mp4, "-frames:v", "1", out])
        tile = cv2.resize(cv2.imread(str(out)), (300, 533), interpolation=cv2.INTER_AREA)
        cv2.putText(tile, f"{s['id']} {s['mode']}", (8, 520),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.44, (235, 224, 198), 2, cv2.LINE_AA)
        tiles.append(tile)

    cols = 4
    rows = math.ceil(len(tiles) / cols)
    while len(tiles) < rows * cols:
        tiles.append(np.zeros_like(tiles[0]))
    grid = np.vstack([np.hstack(tiles[r * cols:(r + 1) * cols]) for r in range(rows)])
    cv2.imwrite(str(review_dir / "contact-sheet.jpg"), grid, [cv2.IMWRITE_JPEG_QUALITY, 92])

    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(cap_mp4)],
        capture_output=True, text=True, check=True,
    ).stdout)
    v_stream = next(st for st in probe["streams"] if st["codec_type"] == "video")
    a_stream = next(st for st in probe["streams"] if st["codec_type"] == "audio")
    stereo_m = measure_ebur128(cap_mp4, mono=False)
    mono_m = measure_ebur128(cap_mp4, mono=True)
    proof_summary = make_waveform_proofs(nar_48k, mix_wav, placed_log)

    to_hash = [cap_mp4, clean_mp4, pic_mp4, srt_p, vtt_p, cover_jpg, music_bed,
               PART_DIR / "assets/branding-overlay.png", voice_orig]
    sums = [f"{sha256_file(x)}  {x.relative_to(PART_DIR)}" for x in to_hash]
    (review_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    report = {
        "episode": "S02E03",
        "part": "B",
        "code_label": timeline["code_label"],
        "footer_title": timeline["footer_title"],
        "recording_source": str(voice_orig.relative_to(PART_DIR)),
        "recording_sha256": sha256_file(voice_orig),
        "recording_true_duration_sec": round(true_dur, 3),
        "video_duration_seconds": round(float(probe["format"]["duration"]), 3),
        "tail_padding_sec": round(float(probe["format"]["duration"]) - true_dur, 3),
        "file_size_bytes": cap_mp4.stat().st_size,
        "file_size_mb": round(cap_mp4.stat().st_size / (1024 * 1024), 2),
        "video_codec": v_stream["codec_name"],
        "video_frames": int(v_stream.get("nb_frames", timeline["total_frames"])),
        "resolution": f"{v_stream['width']}x{v_stream['height']}",
        "fps": v_stream["avg_frame_rate"],
        "audio_codec": a_stream["codec_name"],
        "audio_channels": int(a_stream["channels"]),
        "audio_sample_rate": int(a_stream["sample_rate"]),
        "loudness_calibration_gain_db": round(gain_adj, 2),
        "loudness_stereo": stereo_m,
        "loudness_mono_fold": mono_m,
        "music_score": music_info,
        "anti_white_noise_qa": anti_noise,
        "captions": cap_stats,
        "sfx_cue_count": len(placed_log),
        "placed_sfx": placed_log,
        "waveform_proofs": proof_summary,
        "branding": "Ep 3/4/5 signature കഥാനേരം header/footer (DejaVuSans S02 / E03B, ഹാലാഹലത്തിന്റെ കാർമേഘം)",
        "full_decode_errors": 0,
        "visual_review_note": "Image preview rendering returned 'omitted: unavailable' in this session; animation masks were pixel-segmented (HSV/luma connected components) to prevent uncanny warping. Recommend human visual skim of contact-sheet.jpg and cover.jpg.",
    }
    (review_dir / "validation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main():
    ap = argparse.ArgumentParser(description="S02E03 Part B rendering engine")
    ap.add_argument("--smoke-test", action="store_true")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--reuse-audio", action="store_true")
    args = ap.parse_args()

    timeline = json.loads((PART_DIR / "source/timeline.json").read_text(encoding="utf-8"))
    landmarks = json.loads((PART_DIR / "source/landmarks.json").read_text(encoding="utf-8"))
    D = float(timeline["duration"])

    if args.smoke_test:
        print("=== Smoke Testing S02E03-B ===", flush=True)
        brand_p = build_branding_overlay(timeline)
        srt_p, vtt_p, ass_p, cap_stats = build_captions()
        cover_p = make_cover(timeline, landmarks)
        ctx = RenderContext(timeline, landmarks)
        scenes = timeline["scenes"]
        pts = sorted(set(
            [0, int(timeline["total_frames"]) - 1]
            + [(s["start_frame"] + s["end_frame"]) // 2 for s in scenes]
        ))
        for fi in pts:
            fr = compose_frame(fi, scenes, D, ctx)
            assert fr.shape == (H, W, 3) and fr.dtype == np.uint8
        print(f"SMOKE OK: {len(pts)} frames | brand={brand_p.name} | cover={cover_p.name} | captions={cap_stats}", flush=True)
        return

    print("=== Stage 1: Branding, Captions & Cover ===", flush=True)
    brand_png = build_branding_overlay(timeline)
    srt_p, vtt_p, ass_p, cap_stats = build_captions()
    cover_jpg = make_cover(timeline, landmarks)
    print(f"Captions OK: {json.dumps(cap_stats, ensure_ascii=False)}", flush=True)

    audio_dir = PART_DIR / "audio"
    mix_wav = audio_dir / "S02E03-B-mix.wav"
    nar_48k = audio_dir / "S02E03-B-narration-48k.wav"
    music_bed = audio_dir / "S02E03-B-music-bed.wav"
    if args.reuse_audio and mix_wav.exists() and nar_48k.exists() and music_bed.exists():
        print("=== Stage 2: Reusing verified audio stems ===", flush=True)
        meta = json.loads((PART_DIR / "review/audio-stage.json").read_text(encoding="utf-8"))
        placed_log = meta["placed_log"]
        music_info = meta["music_info"]
        anti_noise = meta["anti_noise"]
        gain_adj = meta["gain_adj"]
        true_dur = meta["true_dur"]
    else:
        print("=== Stage 2: Lossless 48 kHz voice + approved epic music + sparse CC0 SFX ===", flush=True)
        mix_wav, nar_48k, music_bed, placed_log, music_info, anti_noise, gain_adj, true_dur = build_audio(timeline)
        sm = measure_ebur128(mix_wav, mono=False)
        mm = measure_ebur128(mix_wav, mono=True)
        print(f"Audio mix ready: cal={gain_adj:+.2f} dB | stereo={sm} | mono={mm}", flush=True)
        (PART_DIR / "review/audio-stage.json").write_text(json.dumps({
            "placed_log": placed_log, "music_info": music_info,
            "anti_noise": anti_noise, "gain_adj": gain_adj, "true_dur": true_dur,
            "mix_stereo": sm, "mix_mono": mm,
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.audio_only:
            make_waveform_proofs(nar_48k, mix_wav, placed_log)
            return

    print(f"=== Stage 3: Streaming {timeline['total_frames']} frames (RAM-safe, -threads 2) ===", flush=True)
    pic_mp4 = render_picture(timeline, landmarks)

    print("=== Stage 4: Muxing clean & captioned MP4s ===", flush=True)
    brand_fc = (
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.55:alpha=1,"
        f"fade=t=out:st={D - 1.50:.3f}:d=1.50:alpha=1[br];"
        f"[0:v][br]overlay=0:0:format=auto"
    )
    for captioned in (False, True):
        out_name = "S02E03-B-captioned.mp4" if captioned else "S02E03-B-clean.mp4"
        vf_tail = f",ass={ass_p.relative_to(PART_DIR)}[v]" if captioned else "[v]"
        run_ffmpeg([
            "-i", pic_mp4,
            "-loop", "1", "-framerate", str(FPS), "-t", f"{D:.6f}", "-i", brand_png,
            "-i", mix_wav,
            "-filter_complex", brand_fc + vf_tail,
            "-map", "[v]", "-map", "2:a:0",
            "-t", f"{D:.6f}",
            "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            "-movflags", "+faststart",
            PART_DIR / "exports" / out_name,
        ])
        print(f"Muxed {out_name}", flush=True)

    print("=== Stage 5: Full decode check, QA frames, proofs & validation ===", flush=True)
    report = export_qa_and_validate(timeline, nar_48k, mix_wav, music_bed, placed_log, music_info, anti_noise, gain_adj, true_dur, cap_stats)
    print(json.dumps({k: v for k, v in report.items() if k not in ("placed_sfx", "music_score")}, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
