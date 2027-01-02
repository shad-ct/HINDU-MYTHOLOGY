#!/usr/bin/env python3
"""S02E01 Multipart Cinematic Engine — മാർക്കണ്ഡേയൻ (Parts A, B, C).

Builds inside seasons/season-02/episodes/episode-01/ep1-build/part-{a,b,c}/
without touching original recordings, production assets, or finish/.

Key features:
- Lossless WAV header fix: reads raw PCM frames with Python wave.readframes()
  (bypassing Google AI Studio's 2x byterate header quirk) and polyphase-upsamples
  24 kHz mono PCM to 48 kHz with exact durations (A=162.85s, B=144.08s, C=146.84s).
- Signature Ep 3/4/5 കഥാനേരം branding overlay (DejaVuSans Latin episode codes,
  daytime-safe scrim + Gaussian drop shadow, synced fade-in/out).
- Multi-line balanced Malayalam ASS captions with automatic font-size step-down
  so zero lines exceed 840 px and blocks stay clear above the y=1780 footer.
- Original synthesized forest-ashram stereo 48 kHz ambience bed dynamically
  shaped by timeline["ambience_env"] (no battlefield noise, fake birds, or storm).
- CC0 SFX placement with polyphase pitch_rate shifting for sacred bronze bells,
  onset/peak/end alignment, full license attribution from sfx_licenses_verified.json.
- Stereo -16.0 LUFS sidechain-ducked mix (TP <= -2.0 dBFS, stereo + mono-fold checked).
- Localized C1 cv2.remap animation driven by landmarks_verified.json across all
  12 base PNGs (breathing, head nods, hand tremor, cloth/hair, bells, cobra,
  trident, rope, foliage, and cosmic freeze in C01).
- 32 multi-angle camera modes (Lanczos4 overscan crops 1.02x-1.42x + mild unsharp
  only when zoom >= 1.24), 15 progressive LUTs, 10 story-motivated transitions.
- Pinned oil-lamp flicker + C02 golden flare, divine Shiva halo/crescent glint,
  verified glistening tear highlights, tremors, forest pollen/mist/Vrikasura embers.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import gc
import hashlib
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import ndimage, signal

BASE = Path(__file__).resolve().parent        # .../episode-01/ep1-build
EP = BASE.parent                              # .../episode-01
ASSETS_DIR = EP / "production/assets"
LANDMARKS_PATH = BASE / "landmarks_verified.json"
SFX_VERIFIED_PATH = BASE / "sfx_licenses_verified.json"
SFX_ROOT = Path.home() / ".gemini/config/skills/sound-effects/sfx"
SFX_MANIFEST = SFX_ROOT / "manifest.json"

FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf"
LATIN_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W, H, FPS, SR = 1080, 1920, 24, 48000
OVR_W, OVR_H = 1296, 2304     # 1.20x overscan canvas
GRID_W, GRID_H = 216, 384     # 1/6 res smooth warp displacement grid
CAPTION_BASE_SIZE = 48
CAPTION_MAX_WIDTH = 840
LIGHT_W, LIGHT_H = 270, 480   # 1/4 res smooth lighting/bloom/mist/mote canvas
YY_S, XX_S = np.mgrid[0:LIGHT_H, 0:LIGHT_W].astype(np.float32)
YY_NORM_S = np.linspace(0.0, 1.0, LIGHT_H, dtype=np.float32)[:, None]
ML_RUN_RE = re.compile(r"([\u0D00-\u0D7F\u200c\u200d]+)")


def draw_mixed_text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str,
                    ml_font: ImageFont.FreeTypeFont, lat_font: ImageFont.FreeTypeFont,
                    fill, y_lat_offset: int = 3) -> float:
    """Render mixed Malayalam + ASCII/Latin runs without missing-glyph boxes."""
    x, y = float(xy[0]), float(xy[1])
    for part in ML_RUN_RE.split(text):
        if not part:
            continue
        is_ml = bool(ML_RUN_RE.fullmatch(part))
        fnt = ml_font if is_ml else lat_font
        draw.text((x, y if is_ml else y + y_lat_offset), part, font=fnt, fill=fill)
        x += float(fnt.getlength(part))
    return x


# ---------------------------------------------------------------------------
# General Helpers
# ---------------------------------------------------------------------------
def run_ffmpeg(args, cwd: Path):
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


def read_wav_pcm_48k(path: Path) -> tuple[np.ndarray, float]:
    """Read raw PCM WAV frames cleanly via Python wave (ignores bad byterate headers)."""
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
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        signed = (
            b[:, 0].astype(np.int32)
            | (b[:, 1].astype(np.int32) << 8)
            | (b[:, 2].astype(np.int32) << 16)
        )
        signed = np.where(signed >= (1 << 23), signed - (1 << 24), signed)
        data = signed.astype(np.float32) / float(1 << 23)
    else:
        raise ValueError(f"Unsupported sample width {sw} bytes in {path}")
    if nch > 1:
        data = data.reshape(-1, nch).mean(axis=1)
    true_dur = len(data) / float(fr)
    if fr != SR:
        ratio = Fraction(SR, fr).limit_denominator(100)
        data = signal.resample_poly(data, ratio.numerator, ratio.denominator).astype(np.float32)
    return data, true_dur


def decode_audio_ffmpeg(path: Path, channels: int = 2, sr: int = SR) -> np.ndarray:
    """Decode compressed SFX (OGG/etc.) or clean WAVs via ffmpeg to float32."""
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


def load_part_config(part: str):
    p_dir = BASE / f"part-{part}"
    timeline = json.loads((p_dir / "source/timeline.json").read_text(encoding="utf-8"))
    landmarks = json.loads(LANDMARKS_PATH.read_text(encoding="utf-8"))
    return p_dir, timeline, landmarks


def resolve_asset_path(asset_key: str) -> Path:
    path = ASSETS_DIR / f"S02E01-{asset_key}-v01.png"
    if not path.exists():
        raise FileNotFoundError(f"Missing image asset: {path}")
    return path


def load_overscan_bgr(asset_key: str) -> np.ndarray:
    """Aspect-preserving center crop to 9:16 + Lanczos4 resize to overscan canvas."""
    raw = cv2.imread(str(resolve_asset_path(asset_key)), cv2.IMREAD_COLOR)
    if raw is None:
        raise FileNotFoundError(f"Failed to decode image for {asset_key}")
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
def build_branding_overlay(p_dir: Path, timeline: dict) -> Path:
    """Exact signature കഥാനേരം header/footer matching S01E03/E04/E05."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    for y in range(H):
        alpha = int(202 * max(0.0, (y - 1190) / (H - 1190)) ** 1.15)
        if y < 285:
            alpha = max(alpha, int(174 * (1.0 - y / 285.0) ** 1.30))
        if alpha > 0:
            d.line((0, y, W, y), fill=(13, 20, 20, alpha))

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    f_brand = ImageFont.truetype(BOLD_PATH, 36)
    f_code = ImageFont.truetype(LATIN_PATH, 22)
    f_title = ImageFont.truetype(FONT_PATH, 27)
    code_label = timeline["code_label"]
    footer_title = timeline["footer_title"]

    sd.text((70, 67), "കഥാനേരം", font=f_brand, fill=(0, 0, 0, 185))
    sd.text((W - 90, 82), code_label, font=f_code, anchor="ra", fill=(0, 0, 0, 190))
    sd.text((W // 2, 1782), footer_title, font=f_title, anchor="mm", fill=(0, 0, 0, 180))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3.5))
    im = Image.alpha_composite(im, sh)

    d = ImageDraw.Draw(im)
    d.text((70, 65), "കഥാനേരം", font=f_brand, fill="#EEE5D6")
    d.text((W - 90, 80), code_label, font=f_code, anchor="ra", fill="#D1B37C")
    d.line((72, 142, W - 90, 142), fill=(184, 148, 80, 175), width=2)
    d.text((W // 2, 1780), footer_title, font=f_title, anchor="mm", fill="#CDB88D")

    out = p_dir / "assets/branding-overlay.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def _measure_px(text: str, font: ImageFont.FreeTypeFont) -> float:
    return float(font.getlength(text))


def _balanced_k_split(words: list[str], font: ImageFont.FreeTypeFont, max_w: int, k: int):
    """Find balanced partition of words into exactly k lines all <= max_w."""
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

    # General DP for k >= 3 minimizing sum of squared width deviations from mean
    prefix = [0]
    for w in words:
        prefix.append(prefix[-1] + 1)
    # Precompute valid line widths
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
            penalty = (entry[1] - total_est) ** 2 + (18000.0 if (n - idx) == 1 else 0.0)
            return (penalty, [entry[0]])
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
    """Wrap Malayalam text into balanced lines with per-cue font-size step-down.

    Guarantees zero lines overflow max_w while keeping captions clean and clear
    above the y=1780 footer (MarginV=265).
    """
    words = text.split()
    if not words:
        return [text], CAPTION_BASE_SIZE, 0.0

    # Tiered preference: crisp 48px up to 2 lines -> gentle step-down for longer phrases
    attempts = [
        (48, 1), (48, 2),
        (44, 2),
        (42, 2), (42, 3),
        (38, 3),
        (36, 3), (36, 4),
        (32, 4), (30, 5),
    ]
    for fs, k in attempts:
        font = ImageFont.truetype(FONT_PATH, fs)
        if len(words) < k:
            continue
        lines = _balanced_k_split(words, font, max_w, k)
        if lines is not None:
            mx = max(_measure_px(ln, font) for ln in lines)
            return lines, fs, mx

    # Absolute fallback greedy wrap at 30px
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
    mx = max(_measure_px(ln, font) for ln in lines)
    return lines, fs, mx


def build_captions(p_dir: Path, timeline: dict) -> tuple[Path, Path, Path, dict]:
    part_up = timeline["part"].upper()
    tagged_path = p_dir / "source/AUDIO_TAGGED_RECORDED_V02.txt"
    cues = json.loads((p_dir / "source/phrase-timing.json").read_text(encoding="utf-8"))

    # Strict verbatim verification against AUDIO_TAGGED_RECORDED_V02.txt (tags stripped)
    tagged_raw = tagged_path.read_text(encoding="utf-8")
    expected_norm = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tagged_raw)).strip()
    actual_norm = re.sub(r"\s+", " ", " ".join(c["text"] for c in cues)).strip()
    if expected_norm != actual_norm:
        raise ValueError(
            f"Caption mismatch vs {tagged_path.name}!\n"
            f"Expected: {expected_norm[:240]}\nActual:   {actual_norm[:240]}"
        )

    (p_dir / "source/captions.json").write_text(
        json.dumps(cues, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    srt_blocks = [
        f"{i}\n{clock(c['start'], 'srt')} --> {clock(c['end'], 'srt')}\n{c['text']}\n"
        for i, c in enumerate(cues, 1)
    ]
    srt_text = "\n".join(srt_blocks)
    exports = p_dir / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    srt_path = exports / f"S02E01-{part_up}-captions-ml.srt"
    vtt_path = exports / f"S02E01-{part_up}-captions-ml.vtt"
    srt_path.write_text(srt_text, encoding="utf-8")
    vtt_path.write_text(
        "WEBVTT\n\n" + re.sub(r"(\d{2}:\d{2}:\d{2}),(\d{3})", r"\1.\2", srt_text),
        encoding="utf-8",
    )

    # True warm ivory #F6F0E4 in ASS (&HAABBGGRR) = &H00E4F0F6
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
    max_line_px = 0.0
    max_lines = 0
    min_fs = CAPTION_BASE_SIZE
    overflow_count = 0
    stepdown_count = 0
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
        # Keep slight spacing tight on 3-line blocks so vertical clearance stays generous
        body = "\\N".join(lines)
        events.append(
            f"Dialogue: 0,{clock(c['start'], 'ass')},{clock(c['end'], 'ass')},Default,,0,0,0,,"
            f"{{\\fad(140,120){fs_tag}\\fscx96\\fscy96\\t(0,170,\\fscx100\\fscy100)}}{body}"
        )

    ass_path = p_dir / "source/captions.ass"
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    stats = {
        "verbatim_match": True,
        "cue_count": len(cues),
        "max_line_px": round(max_line_px, 1),
        "max_allowed_px": CAPTION_MAX_WIDTH,
        "max_lines": max_lines,
        "min_font_size": min_fs,
        "stepdown_cues": stepdown_count,
        "overflow_lines": overflow_count,
    }
    if overflow_count > 0:
        raise RuntimeError(f"Caption overflow detected in Part {part_up}: {stats}")
    return srt_path, vtt_path, ass_path, stats


# ---------------------------------------------------------------------------
# Stage 2: Audio — Lossless 48 kHz Fix, Forest-Ashram Ambience, CC0 SFX Mix
# ---------------------------------------------------------------------------
def synthesize_forest_ambience(D: float, ambience_env: list, seed: int) -> np.ndarray:
    """DEPRECATED — DO NOT COPY FOR S02E02+ (historical S02E01 build only).

    User explicitly rejected filtered Gaussian white/pink/brown-noise beds on
    2027-01-01 as annoying white noise. For S02E02 and all future episodes,
    use quiet, melodic, story-matched background music (-34 to -36 LUFS pre-duck,
    presence-carved EQ, sidechain ratio=6) per planning/POST_PRODUCTION_STANDARD.md.
    """
    N = int(round(D * SR))
    rng = np.random.default_rng(seed)
    t_axis = np.linspace(0.0, D, N, dtype=np.float32)

    out = np.zeros((N, 2), dtype=np.float32)
    for ch in range(2):
        phase_off = ch * 1.37
        # 1. Warm sub-breeze air (brown-ish low-passed noise)
        n_low = rng.standard_normal(N).astype(np.float32)
        low = butter_filter(n_low, 175.0, btype="lowpass", order=2)
        gust_low = (
            0.62
            + 0.24 * np.sin(2.0 * math.pi * 0.052 * t_axis + phase_off)
            + 0.14 * np.sin(2.0 * math.pi * 0.091 * t_axis + phase_off * 1.9 + 0.7)
        ).astype(np.float32)
        breeze = low * gust_low * 1.4

        # 2. Gentle forest leaf rustle (bandpass pink-ish noise, softly swaying)
        n_mid = rng.standard_normal(N).astype(np.float32)
        mid = butter_filter(n_mid, [280.0, 1180.0], btype="bandpass", order=2)
        gust_mid = (
            0.40
            + 0.30 * np.sin(2.0 * math.pi * 0.073 * t_axis + phase_off + 2.1)
            + 0.18 * np.sin(2.0 * math.pi * 0.137 * t_axis + phase_off * 0.8)
            + 0.12 * np.cos(2.0 * math.pi * 0.031 * t_axis + 0.4)
        ).astype(np.float32)
        leaves = mid * np.clip(gust_mid, 0.05, 1.0) * 0.55

        # 3. Very faint harmonic shrine-air warmth (barely audible open fifth)
        air_mod = 0.75 + 0.25 * np.sin(2.0 * math.pi * 0.044 * t_axis + phase_off * 0.5)
        shrine_air = (
            np.sin(2.0 * math.pi * 110.0 * t_axis + ch * 0.18) * 0.025
            + np.sin(2.0 * math.pi * 165.0 * t_axis + ch * 0.31) * 0.012
        ).astype(np.float32) * air_mod

        sig = breeze + leaves + shrine_air
        del n_low, low, n_mid, mid, breeze, leaves, shrine_air
        out[:, ch] = sig

    # Smooth gentle RMS normalize to -26.0 dBFS before dynamic envelope
    rms = float(np.sqrt(np.mean(out * out))) + 1e-9
    out *= db_to_lin(-26.0) / rms

    # Dynamic act-shaped envelope from timeline["ambience_env"]
    pts = sorted(ambience_env, key=lambda pair: float(pair[0]))
    xs = np.array([float(p[0]) for p in pts], dtype=np.float32)
    ys = np.array([float(p[1]) for p in pts], dtype=np.float32)
    env = np.interp(t_axis, xs, ys).astype(np.float32)
    # Softly smooth envelope transitions (0.18s window) to prevent abrupt steps
    klen = int(0.18 * SR)
    if klen > 3 and klen < N:
        win = np.hanning(klen).astype(np.float32)
        win /= win.sum()
        env = signal.fftconvolve(env, win, mode="same").astype(np.float32)
    env = np.clip(env, 0.0, 1.25)
    # Ensure exact clean tail fade to zero
    fade_in = min(int(0.4 * SR), N // 10)
    if fade_in > 0:
        env[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    out *= env[:, None]
    gc.collect()
    return out


def resample_pitch_rate(clip: np.ndarray, pitch_rate: float) -> np.ndarray:
    """High-quality pitch shifting via bandlimited polyphase resampling.

    pitch_rate < 1.0 lowers pitch and lengthens decay (e.g. bronze temple bell).
    """
    if abs(pitch_rate - 1.0) < 1e-3:
        return clip
    rate = float(pitch_rate)
    if rate > 1.0:
        clip = butter_filter(clip, (SR * 0.45) / rate, btype="lowpass", order=2)
    frac = Fraction(1.0 / rate).limit_denominator(80)
    return signal.resample_poly(clip, frac.numerator, frac.denominator, axis=0).astype(np.float32)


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
    if SFX_VERIFIED_PATH.exists():
        ver = json.loads(SFX_VERIFIED_PATH.read_text(encoding="utf-8"))
        for rel, meta in ver.get("unique_files", {}).items():
            lookup[rel] = meta
    return lookup


def build_audio(p_dir: Path, timeline: dict) -> tuple[Path, Path, list, float, float]:
    part_up = timeline["part"].upper()
    D = float(timeline["duration"])
    N = int(round(D * SR))
    audio_dir = p_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    # 1. Lossless PCM WAV read (bypasses buggy AI Studio byterate header!)
    voice_orig = p_dir / timeline["audio"]
    voice_pcm, true_dur = read_wav_pcm_48k(voice_orig)
    nar_48k = audio_dir / f"S02E01-{part_up}-narration-48k.wav"
    write_wav_pcm16(nar_48k, voice_pcm, SR)
    del voice_pcm

    # 2. Original forest-ashram ambience bed
    seed = {"A": 20101, "B": 20102, "C": 20103}[part_up]
    amb = synthesize_forest_ambience(D, timeline["ambience_env"], seed)
    amb_path = audio_dir / f"S02E01-{part_up}-ambience-bed.wav"
    write_wav_pcm16(amb_path, amb, SR)
    del amb
    gc.collect()

    # 3. CC0 SFX bus with pitch_rate support
    cfg = json.loads((p_dir / "source/sfx-cues.json").read_text(encoding="utf-8"))
    lookup = load_sfx_license_lookup()
    sfx_bus = np.zeros((N, 2), dtype=np.float32)

    credits = [
        f"S02E01 Part {part_up} ({timeline['code_label']}) Sound Credits & Licence Log",
        "=" * 64,
        f"Narration: User-supplied {voice_orig.name} (preserved unmodified; decoded via raw PCM frames to true {true_dur:.2f}s at 48 kHz).",
        "Forest-Ashram Ambience Bed: Original procedural stereo 48 kHz breeze, filtered leaf rustle & subtle shrine air (no music melody, birds, battlefield, or storm).",
        "",
        "Bundled CC0 SFX used (via sound-effects skill; CC0 1.0 requires no attribution, logged for provenance):",
    ]
    used_files = set()
    placed_log = []

    for cue in cfg["cues"]:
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

        pitch_rate = float(cue.get("pitch_rate", 1.0))
        if abs(pitch_rate - 1.0) >= 1e-3:
            clip = resample_pitch_rate(clip, pitch_rate)

        if "lowpass_hz" in cue:
            clip = butter_filter(clip, float(cue["lowpass_hz"]), btype="lowpass", order=2)

        fin = min(int(0.015 * SR), max(1, len(clip) // 4))
        clip[:fin] *= np.linspace(0.0, 1.0, fin, dtype=np.float32)[:, None]
        fout = min(int(float(cue.get("fade_out_sec", 0.08)) * SR), max(1, len(clip) // 2))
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
            attr = meta.get("attribution") or meta.get("credit") or rel
            lic = meta.get("license", "UNKNOWN")
            url = meta.get("source_url", "")
            creator = f"creator={meta['creator']} " if meta.get("creator") else ""
            title = f"title={meta['title']!r} " if meta.get("title") else ""
            credits.append(f"- [{rel}] ({lic}) {title}{creator}{attr} {url}".strip())

    sfx_path = audio_dir / f"S02E01-{part_up}-sfx-stem.wav"
    write_wav_pcm16(sfx_path, sfx_bus, SR)
    del sfx_bus
    gc.collect()
    (p_dir / "review").mkdir(parents=True, exist_ok=True)
    (p_dir / "review/CREDITS-sfx.txt").write_text("\n".join(credits) + "\n", encoding="utf-8")

    # 4. Sidechain-ducked stereo mix calibrated to -16.0 LUFS, TP <= -2.0 dBFS
    raw_mix = audio_dir / f"S02E01-{part_up}-mix-raw.wav"
    mix_path = audio_dir / f"S02E01-{part_up}-mix.wav"
    graph = (
        f"[0:a]aresample={SR},aformat=channel_layouts=stereo,"
        f"apad,atrim=0:{D:.6f},highpass=f=70,"
        f"acompressor=threshold=-20dB:ratio=2.4:attack=8:release=140:makeup=2.2dB,"
        f"asplit=3[v_main][v_key_w][v_key_s];"
        f"[1:a]aresample={SR},atrim=0:{D:.6f}[w];"
        f"[w][v_key_w]sidechaincompress=threshold=0.022:ratio=5.2:attack=12:release=400[w_duck];"
        f"[2:a]aresample={SR},atrim=0:{D:.6f}[s];"
        f"[s][v_key_s]sidechaincompress=threshold=0.032:ratio=2.5:attack=6:release=260[s_duck];"
        f"[v_main][w_duck][s_duck]amix=inputs=3:normalize=0,"
        f"afade=t=out:st={D - 0.45:.3f}:d=0.45,"
        f"alimiter=limit=0.72:level=0:attack=3:release=50[out]"
    )
    run_ffmpeg(
        ["-i", nar_48k, "-i", amb_path, "-i", sfx_path,
         "-filter_complex", graph, "-map", "[out]",
         "-t", f"{D:.6f}", "-ar", str(SR), "-c:a", "pcm_s16le", raw_mix],
        cwd=p_dir,
    )

    total_gain = 0.0
    src_in = raw_mix
    # Two-pass loudness calibration so integrated LUFS hits -16.0 tightly and TP stays <= -2.2 dBFS
    for attempt in range(2):
        meas = measure_ebur128(src_in, mono=False)
        gain_step = max(-10.0, min(10.0, -16.0 - meas.get("integrated_lufs", -16.0)))
        total_gain += gain_step
        lim = 0.62 if attempt == 0 else 0.59  # ~ -4.15..-4.58 dBFS sample ceiling for clean AAC TP
        tmp_out = audio_dir / f"S02E01-{part_up}-mix-pass{attempt}.wav"
        run_ffmpeg(
            ["-i", src_in,
             "-af", f"volume={gain_step:.2f}dB,alimiter=limit={lim:.2f}:level=0:attack=3:release=40",
             "-ar", str(SR), "-c:a", "pcm_s16le", tmp_out],
            cwd=p_dir,
        )
        if attempt == 0:
            chk = measure_ebur128(tmp_out, mono=False)
            if abs(chk.get("integrated_lufs", -16.0) + 16.0) <= 0.25 and chk.get("true_peak_dbfs", -9.0) <= -2.2:
                tmp_out.replace(mix_path)
                break
            src_in = tmp_out
        else:
            tmp_out.replace(mix_path)
            (audio_dir / f"S02E01-{part_up}-mix-pass0.wav").unlink(missing_ok=True)
    raw_mix.unlink(missing_ok=True)
    return mix_path, nar_48k, placed_log, total_gain, true_dur


# ---------------------------------------------------------------------------
# Stage 3: 15 Progressive LUTs, Atmospheric Textures & Verified Character Rig
# ---------------------------------------------------------------------------
def build_color_lut(profile: str) -> np.ndarray:
    x = np.linspace(0.0, 1.0, 256, dtype=np.float32)

    def sc(v, st=0.16, g=1.0, lift=0.0):
        v = np.clip(v, 0.0, 1.0) ** g
        s = v - st * np.sin(2.0 * np.pi * v) / (2.0 * np.pi)
        return np.clip(lift + s * (1.0 - lift), 0.0, 1.0)

    if profile == "dusk_ashram":
        b = sc(x * 0.96, 0.18, 1.03, 0.020) + 0.024 * (1.0 - x) ** 1.7 - 0.015 * x * x
        g = sc(x * 0.98, 0.17, 1.01, 0.014) + 0.008 * x * (1.0 - x)
        r = sc(x * 1.02, 0.17, 0.99, 0.010) + 0.026 * (x ** 1.6)
    elif profile == "longing_shadow":
        b = sc(x * 1.00, 0.17, 1.04, 0.024) + 0.032 * (1.0 - x) ** 1.4
        g = sc(x * 0.96, 0.16, 1.04, 0.018)
        r = sc(x * 0.92, 0.16, 1.04, 0.012) + 0.010 * (x ** 2.0)
    elif profile == "divine_dawn":
        b = sc(x * 0.95, 0.18, 1.00, 0.018) + 0.014 * (1.0 - x) ** 1.8
        g = sc(x * 1.01, 0.17, 0.98, 0.014) + 0.016 * x * (1.0 - x)
        r = sc(x * 1.05, 0.17, 0.96, 0.012) + 0.036 * (x ** 1.35)
    elif profile == "divine_gold":
        b = sc(x * 0.91, 0.19, 1.00, 0.012) - 0.015 * x * x
        g = sc(x * 1.02, 0.18, 0.96, 0.010) + 0.022 * x * (1.0 - x)
        r = sc(x * 1.08, 0.18, 0.93, 0.010) + 0.044 * (x ** 1.25)
    elif profile == "warm_birth":
        b = sc(x * 0.96, 0.14, 1.00, 0.020) + 0.008 * (1.0 - x) ** 2.0
        g = sc(x * 1.01, 0.14, 0.98, 0.016) + 0.014 * x * (1.0 - x)
        r = sc(x * 1.04, 0.14, 0.96, 0.014) + 0.026 * (x ** 1.45)
    elif profile == "amber_worry":
        b = sc(x * 0.94, 0.17, 1.03, 0.018) + 0.022 * (1.0 - x) ** 1.5 - 0.012 * x
        g = sc(x * 0.97, 0.17, 1.02, 0.014)
        r = sc(x * 1.02, 0.17, 0.99, 0.010) + 0.022 * (x ** 1.7)
    elif profile == "fading_evening":
        b = sc(x * 0.99, 0.16, 1.03, 0.022) + 0.026 * (1.0 - x) ** 1.5
        g = sc(x * 0.96, 0.16, 1.03, 0.016)
        r = sc(x * 0.97, 0.16, 1.02, 0.012) + 0.016 * (x ** 1.9)
    elif profile == "solemn_confession":
        b = sc(x * 1.01, 0.16, 1.04, 0.024) + 0.032 * (1.0 - x) ** 1.35
        g = sc(x * 0.97, 0.16, 1.04, 0.018)
        r = sc(x * 0.94, 0.16, 1.03, 0.012) + 0.010 * (x ** 2.1)
    elif profile == "devotion_amber":
        b = sc(x * 0.95, 0.17, 1.01, 0.016) + 0.014 * (1.0 - x) ** 1.6
        g = sc(x * 0.99, 0.16, 0.99, 0.012) + 0.012 * x * (1.0 - x)
        r = sc(x * 1.04, 0.16, 0.96, 0.012) + 0.030 * (x ** 1.45)
    elif profile == "yama_slate":
        b = sc(x * 1.05, 0.19, 1.03, 0.028) + 0.052 * (1.0 - x * 0.35)
        g = sc(x * 0.98, 0.18, 1.04, 0.020) + 0.006 * (1.0 - x)
        r = sc(x * 0.87, 0.18, 1.07, 0.012) - 0.014 * (1.0 - x)
    elif profile == "tense_threshold":
        b = sc(x * 1.04, 0.21, 1.05, 0.022) + 0.044 * (1.0 - x * 0.30)
        g = sc(x * 0.95, 0.20, 1.06, 0.014)
        r = sc(x * 0.88, 0.20, 1.06, 0.010) + 0.018 * (x ** 2.4)
    elif profile == "still_majesty":
        b = sc(x * 0.99, 0.17, 1.01, 0.020) + 0.024 * (1.0 - x) ** 1.5
        g = sc(x * 1.00, 0.16, 0.99, 0.015) + 0.010 * x * (1.0 - x)
        r = sc(x * 1.02, 0.16, 0.98, 0.012) + 0.024 * (x ** 1.6)
    elif profile == "sacred_compassion":
        b = sc(x * 0.96, 0.14, 1.00, 0.020) + 0.010 * (1.0 - x) ** 1.8
        g = sc(x * 1.01, 0.14, 0.98, 0.016) + 0.015 * x * (1.0 - x)
        r = sc(x * 1.03, 0.14, 0.96, 0.014) + 0.025 * (x ** 1.5)
    elif profile == "morning_reunion":
        b = sc(x * 0.95, 0.15, 0.99, 0.018) + 0.008 * (1.0 - x) ** 2.0
        g = sc(x * 1.02, 0.15, 0.96, 0.016) + 0.020 * x * (1.0 - x)
        r = sc(x * 1.05, 0.15, 0.95, 0.014) + 0.032 * (x ** 1.4)
    elif profile == "epilogue_vrikasura":
        b = sc(x * 0.90, 0.22, 1.12, 0.016) + 0.042 * (1.0 - x) ** 1.25
        g = sc(x * 0.78, 0.22, 1.16, 0.008)
        r = sc(x * 0.80, 0.22, 1.12, 0.010) + 0.042 * (x ** 2.2)
    else:
        raise ValueError(f"Unknown LUT profile: {profile}")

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
        "vx": rng.uniform(8, 28), "vy": rng.uniform(-16, 8),
        "phase": rng.uniform(0, 2 * math.pi), "freq": rng.uniform(0.55, 1.7),
        "sway": rng.uniform(10, 26), "r": rng.uniform(1.8, 4.6),
        "b": rng.uniform(0.32, 0.85),
    } for _ in range(62)]
    fore = [{
        "x": rng.uniform(0, W), "y": rng.uniform(0, H),
        "vx": rng.uniform(22, 56), "vy": rng.uniform(-22, 10),
        "phase": rng.uniform(0, 2 * math.pi), "freq": rng.uniform(0.65, 1.5),
        "sway": rng.uniform(16, 40), "r": rng.uniform(5.2, 11.5),
        "b": rng.uniform(0.14, 0.34),
    } for _ in range(14)]
    return mid, fore


def make_vignette_scrim_u8() -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.58)
    ny = (yy - H * 0.45) / (H * 0.62)
    rad = np.sqrt(nx * nx + ny * ny)
    vig = 1.0 - 0.30 * np.clip((rad - 0.56) / 0.94, 0.0, 1.0) ** 1.8
    scrim = 1.0 - 0.24 * np.clip((yy - 1350.0) / 570.0, 0.0, 1.0) ** 1.4
    v = np.clip(np.round(vig * scrim * 255.0), 0, 255).astype(np.uint8)
    return cv2.merge([v, v, v])


def gmask(uu: np.ndarray, vv: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return np.exp(-0.5 * (((uu - cx) / max(rx, 1e-4)) ** 2 + ((vv - cy) / max(ry, 1e-4)) ** 2)).astype(np.float32)


class AshramAnimator:
    """Data-driven C1 smooth cv2.remap rig built directly from landmarks_verified.json."""

    def __init__(self, landmarks: dict, asset_keys: list[str]):
        v, u = np.mgrid[0:GRID_H, 0:GRID_W].astype(np.float32)
        self.u = u / (GRID_W - 1)
        self.v = v / (GRID_H - 1)
        self.base_x = (self.u * (OVR_W - 1)).astype(np.float32)
        self.base_y = (self.v * (OVR_H - 1)).astype(np.float32)
        self.wave_lr = self.u * 26.0 + self.v * 6.0
        self.wave_diag = self.u * 16.0 + self.v * 20.0
        self.rigs = {}
        for key in asset_keys:
            self.rigs[key] = self._build_asset_rig(key, landmarks[key])

    def _m(self, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        return gmask(self.u, self.v, cx, cy, rx, ry)

    def _build_asset_rig(self, key: str, lm: dict) -> dict:
        rig = {"chars": [], "bells": [], "props": [], "foliage": []}

        # Characters
        for cname, pts in lm.get("characters", {}).items():
            entry = {"name": cname}
            if "head" in pts:
                hx, hy = pts["head"]
                r_head = 0.068 if cname != "newborn" else 0.055
                entry["head"] = self._m(hx, hy, r_head, r_head * 0.85)
            if "chest" in pts:
                cx, cy = pts["chest"]
                rx, ry = (0.115, 0.095) if cname not in ("shiva", "yama") else (0.125, 0.105)
                entry["chest"] = self._m(cx, cy, rx, ry)
            if "hands" in pts:
                px, py = pts["hands"]
                entry["hands"] = self._m(px, py, 0.058, 0.048)
            if "cloth" in pts:
                px, py = pts["cloth"]
                entry["cloth"] = self._m(px, py, 0.115, 0.095)
            if "hair" in pts:
                px, py = pts["hair"]
                entry["hair"] = self._m(px, py, 0.068, 0.075)
            if "bundle" in pts:
                px, py = pts["bundle"]
                entry["bundle"] = self._m(px, py, 0.125, 0.075)
            rig["chars"].append(entry)

        # Hanging brass bells (pendulum sway pinned at anchor_u/v!)
        for b in lm.get("bells", []):
            bu, bv = float(b["u"]), float(b["v"])
            au, av = float(b.get("anchor_u", bu)), float(b.get("anchor_v", bv - 0.04))
            rad = float(b.get("radius", 0.04))
            arm = max(0.018, bv - av)
            # Smooth mask around bell body, zeroed at anchor point so ceiling stays rigidly pinned
            body_m = self._m(bu, bv + rad * 0.15, rad * 1.15, rad * 1.35)
            lever = np.clip((self.v - av) / arm, 0.0, 1.45).astype(np.float32)
            rig["bells"].append((body_m * lever, au, av, rad))

        # Key props: cobra, trident, mace, rope, doorway foliage
        props = lm.get("props", {})
        if "cobra" in props:
            px, py = props["cobra"]
            rig["props"].append(("cobra", self._m(px, py, 0.052, 0.052)))
        if "trident" in props:
            px, py = props["trident"]
            rig["props"].append(("trident", self._m(px, py, 0.045, 0.085)))
        if "rope" in props:
            px, py = props["rope"]
            rig["props"].append(("rope", self._m(px, py, 0.058, 0.095)))
        if "rope_hand" in props:
            px, py = props["rope_hand"]
            rig["props"].append(("rope_hand", self._m(px, py, 0.052, 0.085)))
        if "palm_leaf" in props:
            px, py = props["palm_leaf"]
            rig["props"].append(("palm_leaf", self._m(px, py, 0.075, 0.036)))

        for zone in props.get("foliage_zones", []):
            fx, fy, fr = float(zone[0]), float(zone[1]), float(zone[2])
            rig["foliage"].append(self._m(fx, fy, fr, fr * 0.72))

        return rig

    def animate(self, asset_key: str, mode: str, img_ovr: np.ndarray, t: float, u_scene: float) -> np.ndarray:
        rig = self.rigs[asset_key]
        dx = np.zeros((GRID_H, GRID_W), dtype=np.float32)
        dy = np.zeros((GRID_H, GRID_W), dtype=np.float32)

        # Cosmic freeze in C01: nearly halt world motion while keeping tense breathing
        is_freeze = (mode == "noose_freeze")
        is_teaser = (mode == "vrikasura_teaser")
        is_clinging = (mode in ("linga_refuge", "noose_freeze"))
        is_sad = (mode in ("mother_cu", "mother_tear_cu", "door_mother", "father_confess", "worry_callback"))
        is_devotion = (mode in ("devotion_wide", "wide", "couple_cu"))
        is_gust = (mode == "lamp_sway")
        is_dawn_awe = (mode in ("wide_reveal", "kalantaka_wide", "kalantaka_hero", "dawn_flare"))

        env_mult = 0.07 if is_freeze else (1.55 if is_gust else (0.65 if is_teaser else 1.0))

        for ci, c in enumerate(rig["chars"]):
            name = c["name"]
            ph = ci * 1.13
            if is_freeze and name != "markandeya":
                # Yama & world frozen completely still!
                continue

            if name == "shiva":
                # Serene divine stillness — slow regal breath, faint gentle head poise
                breath = math.sin(t * 1.15 + ph)
                if "chest" in c:
                    dy += c["chest"] * (2.1 * breath)
                if "head" in c:
                    dx += c["head"] * (0.9 * math.sin(t * 0.55 + ph))
                if "hands" in c:
                    dy += c["hands"] * (1.2 * math.sin(t * 0.95))
                    if mode == "blessing_close":
                        dy += c["hands"] * (1.6 * math.sin(t * 1.4))
                if "cloth" in c:
                    dy += c["cloth"] * (2.4 * env_mult * np.sin(self.wave_lr - t * 3.8))
                    dx += c["cloth"] * (1.8 * env_mult * np.cos(self.wave_diag - t * 3.2))
                if "hair" in c:
                    dx += c["hair"] * (2.5 * env_mult * np.sin(self.wave_lr - t * 4.4))

            elif name == "yama":
                # Heavy authoritative stillness, tiny menacing drape drift
                breath = math.sin(t * 1.45 + ph)
                if "chest" in c:
                    dy += c["chest"] * (2.4 * breath)
                if "head" in c:
                    if mode == "yama_bows":
                        bow = ease_in_out(u_scene)
                        dy -= c["head"] * (4.2 * bow)  # subtle respectful nod downward
                    else:
                        dy += c["head"] * (0.9 * math.sin(t * 0.72))
                if "cloth" in c:
                    dx += c["cloth"] * (2.2 * env_mult * np.sin(self.wave_diag - t * 3.9))

            elif name == "newborn":
                cradle = math.sin(t * 1.25)
                if "head" in c:
                    dy += c["head"] * (1.4 * math.sin(t * 2.1))
                    dx += c["head"] * (1.8 * cradle)
                if "bundle" in c:
                    dx += c["bundle"] * (2.2 * cradle)
                    dy += c["bundle"] * (1.2 * math.cos(t * 1.25))

            else:
                # Mrikandu, Marudvati, Markandeya
                b_freq = 2.6 if is_clinging else (1.85 if is_sad else (1.45 if is_devotion else 1.65))
                b_amp = 3.2 if is_clinging else (3.0 if is_sad else 2.2)
                if is_freeze and name == "markandeya":
                    b_amp = 2.1
                breath = math.sin(t * b_freq + ph)
                if "chest" in c:
                    dy += c["chest"] * (b_amp * breath)
                if "head" in c:
                    if is_clinging and name == "markandeya":
                        dx += c["head"] * (1.1 * math.sin(t * 6.5) * 0.5 + 1.0 * math.sin(t * 1.2))
                        dy += c["head"] * (1.0 * math.sin(t * 1.9))
                    elif is_sad:
                        dy -= c["head"] * (1.8 * ease_in_out(u_scene) + 0.9 * math.sin(t * 1.1 + ph))
                        dx += c["head"] * (1.1 * math.sin(t * 0.65 + ph))
                    else:
                        dx += c["head"] * (1.2 * math.sin(t * 0.72 + ph))
                        dy += c["head"] * (0.9 * math.sin(t * 1.3 + ph))
                if "hands" in c:
                    if is_clinging and name == "markandeya":
                        # Tiny anxious tremor gripping stone linga
                        dx += c["hands"] * (1.2 * math.sin(t * 9.5))
                        dy += c["hands"] * (0.9 * math.cos(t * 8.2))
                    elif name == "mrikandu" and mode in ("wide_learn", "father_confess"):
                        dx += c["hands"] * (2.2 * math.sin(t * 2.1))
                        dy += c["hands"] * (1.5 * math.cos(t * 1.7))
                    elif is_sad:
                        dx += c["hands"] * (1.2 * math.sin(t * 7.8) * 0.45)
                if "cloth" in c:
                    dx += c["cloth"] * (2.2 * env_mult * np.sin(self.wave_diag - t * 3.8 + ph))
                    dy += c["cloth"] * (1.1 * env_mult * np.cos(self.wave_lr - t * 3.2 + ph))

        # Hanging brass bells gentle pendulum sway
        for bi, (bmask, _au, _av, _rad) in enumerate(rig["bells"]):
            sway_amp = (4.8 if is_gust else (1.9 if is_dawn_awe else 2.2)) * (0.04 if is_freeze else 1.0)
            swing = math.sin(t * (2.15 + bi * 0.3) + bi * 0.9) + 0.35 * math.sin(t * 1.1)
            dx -= bmask * (sway_amp * swing)

        # Props (cobra hood, trident cloth/tassel, Yama rope coil, palm leaf)
        for pkind, pmask in rig["props"]:
            if pkind == "cobra":
                sw = 0.05 if is_freeze else 1.0
                dx += pmask * (2.2 * sw * math.sin(t * 1.55))
                dy += pmask * (1.4 * sw * math.cos(t * 1.15))
            elif pkind == "trident":
                dx += pmask * (1.4 * env_mult * np.sin(self.wave_lr - t * 4.5))
            elif pkind in ("rope", "rope_hand"):
                sw = 0.05 if is_freeze else (1.8 if mode == "linga_refuge" else 0.85)
                dx += pmask * (2.4 * sw * np.sin(self.wave_diag - t * 3.1))
            elif pkind == "palm_leaf":
                dy += pmask * (1.2 * math.sin(t * 2.4))

        # Gentle forest canopy foliage breeze
        if not is_freeze:
            fol_amp = 4.6 if is_gust else (2.0 if is_teaser else 2.8)
            wf = np.sin(self.wave_lr * 0.9 - t * (5.2 if is_gust else 2.8))
            for fm in rig["foliage"]:
                dx += fm * (fol_amp * wf)
                dy += fm * (fol_amp * 0.42 * np.cos(self.wave_diag * 0.8 - t * 2.4))

        mx = cv2.resize(self.base_x + dx, (OVR_W, OVR_H), interpolation=cv2.INTER_LINEAR)
        my = cv2.resize(self.base_y + dy, (OVR_W, OVR_H), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(img_ovr, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


# ---------------------------------------------------------------------------
# Camera Framing (All 32 modes), Coordinate Projection & VFX Helpers
# ---------------------------------------------------------------------------
def get_camera_spec(mode: str, u: float, t: float) -> dict:
    eu = ease_in_out(u)
    eout = ease_out(u)
    # Defaults
    zoom, cx, cy, angle = 1.04 + 0.06 * eu, 0.50, 0.46, 0.0
    dx, dy = 1.4 * math.sin(t * 0.62) + 0.6 * math.cos(t * 1.15), 1.1 * math.cos(t * 0.48)
    bloom_k = 0.20
    mist_tint = (128, 138, 146)
    mist_alpha = 0.11
    mist_band = (0.48, 0.28)
    mote_mode = "pollen"
    mote_speed = 1.0
    mote_strength = 0.85
    shaft_cfg = None
    aura_gain = 0.0
    flare_gain = 0.0
    sat_mult = 1.0
    exposure = 1.0

    # --- Part A (11 modes) ---
    if mode == "wide":
        zoom, cx, cy = 1.02 + 0.07 * eu, 0.48 + 0.02 * eu, 0.46 - 0.02 * eu
        bloom_k, mist_tint, mist_alpha = 0.24, (118, 136, 158), 0.13
        shaft_cfg = ((0.90, 0.04), math.radians(126), 0.12, (110, 170, 235))
    elif mode == "lamp_cu":
        zoom, cx, cy = 1.16 + 0.22 * eu, 0.59 + 0.10 * eu, 0.49 + 0.04 * eu
        bloom_k, mist_tint, mist_alpha = 0.34, (108, 132, 165), 0.10
        dx *= 0.6; dy *= 0.6
    elif mode == "couple_cu":
        zoom, cx, cy = 1.22 + 0.13 * eu, 0.40 + 0.03 * eu, 0.46 - 0.02 * eu
        bloom_k, mist_tint, mist_alpha = 0.24, (118, 128, 148), 0.10
        dx *= 0.5; dy *= 0.5
    elif mode == "mother_cu":
        zoom, cx, cy = 1.28 + 0.12 * eu, 0.48 + 0.03 * eu, 0.43 - 0.02 * eu
        angle = -0.5 * eu
        bloom_k, sat_mult = 0.16, 0.90 - 0.08 * eu
        mist_tint, mist_alpha = (112, 118, 134), 0.11
        dx *= 0.4; dy *= 0.4
    elif mode == "wide_reveal":
        zoom, cx, cy = 1.02 + 0.09 * eu, 0.49 + 0.04 * eu, 0.46 - 0.06 * eu
        bloom_k, aura_gain = 0.32, 0.58 + 0.20 * math.sin(t * 1.4)
        shaft_cfg = ((0.80, 0.04), math.radians(128), 0.22, (125, 200, 255))
        mist_tint, mist_alpha = (128, 168, 212), 0.14
        mote_strength = 1.1
    elif mode == "shiva_med":
        zoom, cx, cy = 1.20 + 0.12 * eu, 0.65 + 0.04 * eu, 0.36 - 0.04 * eu
        bloom_k, aura_gain = 0.30, 0.52 + 0.12 * math.sin(t * 1.2)
        shaft_cfg = ((0.84, 0.02), math.radians(124), 0.18, (130, 205, 255))
        dx *= 0.45; dy *= 0.45
    elif mode == "couple_choice":
        zoom, cx, cy = 1.18 + 0.13 * eu, 0.35 - 0.05 * eu, 0.48 - 0.02 * eu
        bloom_k, aura_gain = 0.18, 0.24
        sat_mult = 0.92 - 0.08 * eu
        mote_speed = 0.32
        dx *= 0.25; dy *= 0.25
    elif mode == "wide_birth":
        zoom, cx, cy = 1.14 - 0.11 * eout, 0.46 + 0.04 * eu, 0.46 - 0.02 * eu
        bloom_k = 0.26
        shaft_cfg = ((0.90, 0.02), math.radians(130), 0.19, (135, 205, 250))
        mist_tint, mist_alpha = (145, 178, 210), 0.11
    elif mode == "wide_learn":
        zoom, cx, cy = 1.02 + 0.08 * eu, 0.48 + 0.04 * eu, 0.46
        bloom_k = 0.22
        shaft_cfg = ((0.86, 0.02), math.radians(126), 0.14, (135, 198, 244))
        mist_tint, mist_alpha = (132, 160, 188), 0.10
    elif mode == "door_mother":
        zoom, cx, cy = 1.18 + 0.20 * eu, 0.35 - 0.07 * eu, 0.34 - 0.05 * eu
        angle = -0.6 * eu
        bloom_k, sat_mult = 0.14, 0.88 - 0.08 * eu
        mist_tint, mist_alpha = (96, 106, 122), 0.14
        dx *= 0.35; dy *= 0.35
    elif mode == "worry_callback":
        zoom, cx, cy = 1.04 + 0.18 * eu, 0.49 - 0.04 * eu, 0.44 - 0.02 * eu
        bloom_k, sat_mult = 0.18, 0.92 - 0.10 * eu
        mist_tint, mist_alpha = (108, 118, 134), 0.12
        dx *= 0.35; dy *= 0.35

    # --- Part B (11 modes) ---
    elif mode == "wide_family":
        zoom, cx, cy = 1.02 + 0.07 * eu, 0.50 - 0.01 * eu, 0.47 - 0.02 * eu
        bloom_k, mist_tint, mist_alpha = 0.18, (118, 126, 144), 0.11
    elif mode == "mother_tear_cu":
        zoom, cx, cy = 1.24 + 0.16 * eu, 0.52 + 0.01 * eu, 0.44 - 0.04 * eu
        bloom_k, sat_mult = 0.14, 0.86 - 0.06 * eu
        mist_tint, mist_alpha = (108, 114, 130), 0.10
        dx *= 0.32; dy *= 0.32
    elif mode == "boy_asks":
        zoom, cx, cy = 1.20 + 0.14 * eu, 0.62 + 0.04 * eu, 0.45 - 0.02 * eu
        bloom_k, mist_tint, mist_alpha = 0.18, (118, 124, 138), 0.09
        dx *= 0.40; dy *= 0.40
    elif mode == "father_confess":
        zoom, cx, cy = 1.18 + 0.14 * eu, 0.38 - 0.04 * eu, 0.45 - 0.02 * eu
        angle = -0.45 * eu
        bloom_k, sat_mult = 0.14, 0.85
        mist_tint, mist_alpha = (102, 110, 126), 0.12
        dx *= 0.30; dy *= 0.30
    elif mode == "comfort_wide":
        zoom, cx, cy = 1.16 - 0.13 * eout, 0.48 + 0.02 * eu, 0.44 + 0.02 * eu
        bloom_k = 0.22
        mist_tint, mist_alpha = (120, 140, 165), 0.10
    elif mode == "devotion_wide":
        zoom, cx, cy = 1.02 + 0.10 * eu, 0.48 + 0.03 * eu, 0.46 - 0.02 * eu
        bloom_k = 0.26
        shaft_cfg = ((0.88, 0.04), math.radians(125), 0.15, (128, 192, 240))
        mist_tint, mist_alpha = (128, 152, 180), 0.12
    elif mode == "fateful_day":
        zoom, cx, cy = 1.10 + 0.14 * eu, 0.46 + 0.06 * eu, 0.44 - 0.02 * eu
        bloom_k, sat_mult = 0.16, 0.92 - 0.16 * eu
        mist_tint, mist_alpha = (118, 110, 102), 0.16
        mote_mode, mote_speed, mote_strength = "cool_motes", 0.35, 0.7
    elif mode == "lamp_sway":
        zoom, cx, cy = 1.24 + 0.18 * eu, 0.66 + 0.06 * eu, 0.49 + 0.03 * eu
        bloom_k, sat_mult = 0.30, 0.80
        mist_tint, mist_alpha, mist_band = (140, 122, 106), 0.22, (0.40, 0.26)
        mote_mode, mote_speed, mote_strength = "cool_motes", 1.85, 0.95
    elif mode == "yama_reveal":
        zoom, cx, cy = 1.03 + 0.10 * eu, 0.52 + 0.04 * eu, 0.46 - 0.05 * eu
        bloom_k, sat_mult = 0.16, 0.78
        mist_tint, mist_alpha, mist_band = (146, 126, 106), 0.24, (0.36, 0.26)
        mote_mode, mote_speed, mote_strength = "cool_motes", 0.65, 0.80
        # Monumental entrance tremor at t=99.05s
        dt = t - 99.05
        if 0.0 <= dt < 0.65:
            amp = math.exp(-dt * 6.8) * 10.5
            dx += amp * math.sin(dt * 44.0)
            dy += amp * 0.8 * math.cos(dt * 37.0)
    elif mode == "yama_close":
        zoom, cx, cy = 1.20 + 0.18 * eu, 0.68 + 0.04 * eu, 0.36 - 0.04 * eu
        bloom_k, sat_mult = 0.14, 0.76
        mist_tint, mist_alpha, mist_band = (142, 122, 102), 0.22, (0.34, 0.25)
        mote_mode, mote_speed, mote_strength = "cool_motes", 0.55, 0.75
        dx *= 0.35; dy *= 0.35
    elif mode == "linga_refuge":
        zoom, cx, cy = 1.03 + 0.13 * eu, 0.50 - 0.02 * eu, 0.48 - 0.03 * eu
        bloom_k, sat_mult = 0.20, 0.82
        mist_tint, mist_alpha, mist_band = (138, 118, 100), 0.20, (0.36, 0.28)
        mote_mode, mote_speed, mote_strength = "cool_motes", 0.90, 0.85

    # --- Part C (10 modes) ---
    elif mode == "noose_freeze":
        zoom, cx, cy = 1.08 + 0.14 * eu, 0.50 - 0.04 * eu, 0.50 - 0.03 * eu
        bloom_k, sat_mult = 0.18, 0.78
        mist_tint, mist_alpha, mist_band = (134, 118, 106), 0.18, (0.40, 0.28)
        # Cosmic halt: drifting motes nearly frozen in mid-air!
        mote_mode, mote_speed, mote_strength = "cool_motes", 0.04, 0.95
        dx *= 0.12; dy *= 0.12
        # Subtle stone-floor tremor around t=9.25s
        dt = t - 9.25
        if -0.15 <= dt < 1.35:
            env = math.exp(-((dt - 0.35) / 0.45) ** 2)
            dx += 4.2 * env * math.sin(t * 36.0)
            dy += 5.4 * env * math.cos(t * 41.0)
    elif mode == "dawn_flare":
        zoom, cx, cy = 1.28 - 0.16 * eu, 0.52 - 0.04 * eu, 0.48 - 0.06 * eu
        # Dramatic golden oil-lamp flare peaking at t=23.0s!
        flare_gain = 1.25 * math.exp(-((t - 23.0) / 2.2) ** 2) + 0.42 * eu
        aura_gain = 0.25 + 0.75 * ease_in_out(max(0.0, (t - 20.5) / 7.2))
        bloom_k = 0.28 + 0.26 * flare_gain
        shaft_cfg = ((0.58, 0.36), math.radians(102), 0.12 + 0.18 * eu, (135, 205, 255))
        mist_tint, mist_alpha = (128, 155, 185), 0.15
        mote_strength = 1.05
    elif mode == "kalantaka_wide":
        zoom, cx, cy = 1.02 + 0.10 * eu, 0.49 - 0.01 * eu, 0.46 - 0.07 * eu
        aura_gain = 0.95 + 0.22 * math.sin(t * 1.8)
        bloom_k = 0.40 + 0.06 * math.sin(t * 1.6)
        shaft_cfg = ((0.46, 0.22), math.radians(96), 0.26, (140, 212, 255))
        mist_tint, mist_alpha = (130, 178, 226), 0.15
        mote_strength = 1.20
        # Majestic manifestation entrance shock at t=27.85s
        dt = t - 27.85
        if 0.0 <= dt < 0.75:
            amp = math.exp(-dt * 5.8) * 11.0
            dx += amp * 0.7 * math.sin(dt * 42.0)
            dy += amp * math.cos(dt * 35.0)
    elif mode == "kalantaka_hero":
        zoom, cx, cy = 1.18 + 0.14 * eu, 0.47 - 0.01 * eu, 0.38 - 0.05 * eu
        aura_gain = 0.72 + 0.14 * math.sin(t * 1.3)
        bloom_k = 0.34
        shaft_cfg = ((0.46, 0.18), math.radians(96), 0.20, (138, 206, 252))
        mist_tint, mist_alpha = (132, 170, 210), 0.13
        dx *= 0.40; dy *= 0.40
    elif mode == "standoff_wide":
        zoom, cx, cy = 1.02 + 0.08 * eu, 0.50 + 0.01 * eu, 0.45 - 0.03 * eu
        aura_gain = 0.48
        bloom_k = 0.26
        shaft_cfg = ((0.60, 0.14), math.radians(118), 0.16, (138, 200, 245))
        mist_tint, mist_alpha = (128, 152, 178), 0.12
    elif mode == "yama_bows":
        zoom, cx, cy = 1.12 + 0.16 * eu, 0.56 + 0.09 * eu, 0.42 - 0.03 * eu
        aura_gain = 0.30 * (1.0 - 0.4 * eu)
        bloom_k = 0.24
        mist_tint, mist_alpha = (126, 148, 174), 0.11
        dx *= 0.40; dy *= 0.40
    elif mode == "blessing_close":
        zoom, cx, cy = 1.06 + 0.18 * eu, 0.50 - 0.02 * eu, 0.46 - 0.05 * eu
        aura_gain = 0.48 + 0.10 * math.sin(t * 1.2)
        bloom_k = 0.30
        shaft_cfg = ((0.82, 0.08), math.radians(126), 0.20, (140, 208, 252))
        mist_tint, mist_alpha = (136, 178, 216), 0.12
    elif mode == "reunion_morning":
        zoom, cx, cy = 1.14 - 0.12 * eout, 0.56 - 0.06 * eu, 0.45 - 0.01 * eu
        bloom_k = 0.30
        shaft_cfg = ((0.88, 0.02), math.radians(130), 0.24, (148, 216, 255))
        mist_tint, mist_alpha = (150, 188, 222), 0.12
        mote_strength = 1.15
    elif mode == "sage_epilogue":
        zoom, cx, cy = 1.04 + 0.14 * eu, 0.52 + 0.02 * eu, 0.44 - 0.03 * eu
        bloom_k = 0.26
        shaft_cfg = ((0.84, 0.04), math.radians(128), 0.18, (142, 206, 248))
        mist_tint, mist_alpha = (142, 176, 210), 0.11
    elif mode == "vrikasura_teaser":
        zoom, cx, cy = 1.06 + 0.20 * eu, 0.48 - 0.01 * eu, 0.41 - 0.08 * eu
        bloom_k, sat_mult, exposure = 0.22, 0.72 - 0.12 * eu, 0.88 - 0.12 * eu
        aura_gain = -0.35  # signals eerie indigo/ember backlight instead of golden halo
        mist_tint, mist_alpha, mist_band = (74, 58, 92), 0.22, (0.38, 0.30)
        mote_mode, mote_speed, mote_strength = "vrikasura_embers", 0.78, 1.35
    else:
        raise ValueError(f"Unhandled camera mode: {mode}")

    zoom = max(1.02, min(1.44, zoom))
    return {
        "zoom": zoom, "cx": cx, "cy": cy, "angle": angle, "dx": dx, "dy": dy,
        "bloom_k": bloom_k, "mist_tint": mist_tint, "mist_alpha": mist_alpha,
        "mist_band": mist_band, "mote_mode": mote_mode, "mote_speed": mote_speed,
        "mote_strength": mote_strength, "shaft_cfg": shaft_cfg,
        "aura_gain": aura_gain, "flare_gain": flare_gain,
        "sat_mult": sat_mult, "exposure": exposure,
    }


def warp_camera(img: np.ndarray, zoom: float, cx: float, cy: float,
                angle_deg: float = 0.0, dx_px: float = 0.0, dy_px: float = 0.0) -> np.ndarray:
    sh, sw = img.shape[:2]
    eff = (W / sw) * zoom
    hw = (W * 0.5) / eff
    hh = (H * 0.5) / eff
    pad = 18.0 / eff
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
        mask = np.clip((lum - 148.0) / 82.0, 0.0, 1.0) * np.clip((r - b - 10.0) / 55.0, 0.0, 1.0)
    else:
        mask = np.clip((lum - 155.0) / 80.0, 0.0, 1.0)
    src = small_f * mask[:, :, None]
    return (cv2.GaussianBlur(src, (0, 0), 7.0) * 0.65 + cv2.GaussianBlur(src, (0, 0), 19.0) * 0.80) * intensity


def apply_bloom(frame_bgr: np.ndarray, intensity: float, warm_only: bool = True) -> np.ndarray:
    """Full-frame bloom helper (used by make_cover)."""
    if intensity <= 0.01:
        return frame_bgr
    small_f = cv2.resize(frame_bgr, (LIGHT_W, LIGHT_H), interpolation=cv2.INTER_AREA).astype(np.float32)
    glow = compute_bloom_small(small_f, intensity, warm_only=warm_only)
    if glow is None:
        return frame_bgr
    up = cv2.resize(np.clip(glow, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.add(frame_bgr, up)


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
                       animator: AshramAnimator, luts: dict, mist_tile: np.ndarray,
                       mid_pts: list, fore_pts: list, vig_u8: np.ndarray,
                       grain_bank: list, frame_idx: int) -> np.ndarray:
    asset_key = scene["asset"]
    mode = scene["mode"]
    cam = get_camera_spec(mode, u, t)
    zoom, cx, cy, angle, dx, dy = cam["zoom"], cam["cx"], cam["cy"], cam["angle"], cam["dx"], cam["dy"]

    # 1. Localized character/cloth/bell/cobra/foliage animation on overscan canvas
    anim_ovr = animator.animate(asset_key, mode, img_ovr, t, u)

    # 2. Multi-angle bilinear overscan crop (+ mild unsharp only on close-ups zoom >= 1.24)
    frame = warp_camera(anim_ovr, zoom, cx, cy, angle_deg=angle, dx_px=dx, dy_px=dy)
    if zoom >= 1.24:
        blurred = cv2.GaussianBlur(frame, (0, 0), 1.0)
        frame = cv2.addWeighted(frame, 1.20, blurred, -0.20, 0)

    # 3. Progressive LUT + saturation LUT + exposure (all SIMD uint8 OpenCV!)
    w_lut = 0.0 if scene["lut_mix"] == "const0" else ease_in_out(u)
    frame = blend_lut(frame, luts[scene["lut_a"]], luts[scene["lut_b"]], w_lut)

    if abs(cam["sat_mult"] - 1.0) > 0.01:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        s_lut = np.clip(np.arange(256, dtype=np.float32) * cam["sat_mult"], 0, 255).astype(np.uint8)
        hsv[:, :, 1] = cv2.LUT(hsv[:, :, 1], s_lut)
        frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    if abs(cam["exposure"] - 1.0) > 0.01:
        frame = cv2.convertScaleAbs(frame, alpha=cam["exposure"], beta=0.0)

    # 4. Fuse ALL smooth atmospheric lighting into ONE 1/4-res float32 accumulator
    small_f = cv2.resize(frame, (LIGHT_W, LIGHT_H), interpolation=cv2.INTER_AREA).astype(np.float32)
    warm_bloom = cam["mote_mode"] not in ("cool_motes", "vrikasura_embers")
    add_s = compute_bloom_small(small_f, cam["bloom_k"], warm_only=warm_bloom)
    if add_s is None:
        add_s = np.zeros((LIGHT_H, LIGHT_W, 3), dtype=np.float32)

    # Shiva backlit divine aura + crescent glint (or eerie Vrikasura backlight)
    aura = lm.get("aura")
    if aura and abs(cam["aura_gain"]) > 0.01:
        ax, ay = map_norm_to_screen(aura["u"], aura["v"], zoom, cx, cy, angle, dx, dy)
        rx_s = aura["rx"] * zoom * LIGHT_W
        ry_s = aura["ry"] * zoom * LIGHT_H
        dist2 = ((XX_S - ax * 0.25) / max(rx_s, 8.0)) ** 2 + ((YY_S - ay * 0.25) / max(ry_s, 8.0)) ** 2
        if cam["aura_gain"] > 0:
            pulse = 0.90 + 0.12 * math.sin(t * 2.1)
            halo = np.exp(-dist2 * 1.45) * 0.34 * cam["aura_gain"] * pulse
            add_s += halo[:, :, None] * np.array([95.0, 198.0, 255.0], dtype=np.float32)[None, None, :]
        else:
            halo = np.exp(-dist2 * 1.6) * 0.32 * abs(cam["aura_gain"])
            add_s += halo[:, :, None] * np.array([75.0, 52.0, 145.0], dtype=np.float32)[None, None, :]

    crescent = lm.get("crescent")
    if crescent and cam["aura_gain"] > 0.05:
        crx, cry = map_norm_to_screen(crescent["u"], crescent["v"], zoom, cx, cy, angle, dx, dy)
        if 8 < crx < W - 8 and 8 < cry < H - 8:
            gl = np.exp(-(((XX_S - crx * 0.25) ** 2 + (YY_S - cry * 0.25) ** 2) / (5.5 ** 2)))
            shimmer = 0.22 + 0.18 * (0.5 + 0.5 * math.sin(t * 2.6 + 0.4))
            add_s += (gl * shimmer)[:, :, None] * np.array([215.0, 238.0, 255.0], dtype=np.float32)[None, None, :]

    # Exact pinned oil-lamp flame flicker + warm radial bloom
    lamps = lm.get("lamps", [])
    if lamps:
        lamp_acc = np.zeros((LIGHT_H, LIGHT_W), dtype=np.float32)
        for li, lamp in enumerate(lamps):
            lu, lv = float(lamp["u"]), float(lamp["v"])
            base_int = float(lamp.get("intensity", 0.9))
            role = lamp.get("role", "primary")
            if mode == "lamp_sway" and role == "primary":
                wx = 0.012 * math.sin(t * 14.5) + 0.008 * math.cos(t * 23.1)
                wy = -0.003 * abs(math.sin(t * 12.0))
                flick = 0.92 + 0.34 * math.sin(t * 13.7) + 0.20 * math.cos(t * 21.3)
            elif mode == "noose_freeze":
                wx = wy = 0.0
                flick = 0.96 + 0.05 * math.sin(t * 1.4 + li)
            elif mode == "vrikasura_teaser":
                wx = wy = 0.0
                flick = 0.65 + 0.18 * math.sin(t * 6.5 + li) + 0.10 * math.cos(t * 11.2)
            else:
                wx = 0.002 * math.sin(t * 7.1 + li * 1.7)
                wy = -0.001 * abs(math.sin(t * 5.8 + li))
                flick = 0.88 + 0.16 * math.sin(t * 8.1 + li) + 0.10 * math.sin(t * 14.8 + li * 2.1)

            if role == "primary" and cam["flare_gain"] > 0.01:
                flick += 1.65 * cam["flare_gain"]

            lx, ly = map_norm_to_screen(lu + wx, lv + wy, zoom, cx, cy, angle, dx, dy)
            if -120 < lx < W + 120 and -120 < ly < H + 120:
                d2 = (XX_S - lx * 0.25) ** 2 + (YY_S - ly * 0.25) ** 2
                gr = float(lamp.get("glow_radius", 0.10)) * LIGHT_W * zoom * (0.85 if role == "background" else 1.0)
                if role == "primary" and cam["flare_gain"] > 0.01:
                    gr *= (1.0 + 0.95 * cam["flare_gain"])
                core_r = max(2.2, float(lamp.get("radius", 0.02)) * LIGHT_W * zoom * 0.72)
                core = np.exp(-d2 / (core_r ** 2)) * (0.58 if role == "primary" else 0.42)
                halo = np.exp(-d2 / (max(gr, 8.0) ** 2)) * (0.28 if role == "primary" else 0.16)
                lamp_acc += (core + halo) * flick * base_int

        col_lamp = (
            np.array([30.0, 105.0, 235.0], dtype=np.float32)
            if mode == "vrikasura_teaser"
            else np.array([58.0, 178.0, 255.0], dtype=np.float32)
        )
        add_s += lamp_acc[:, :, None] * col_lamp[None, None, :]

    # Volumetric god-rays / morning sun shafts
    if cam["shaft_cfg"] is not None:
        sc = cam["shaft_cfg"]
        beams = compute_sun_shafts_small(sc[0], sc[1], sc[2], sc[3], t)
        if beams is not None:
            add_s += beams * (1.0 - small_f * (0.12 / 255.0))

    # Gentle drifting forest mist band (cool slate-blue in Yama doorway, golden haze at dawn)
    th, tw = mist_tile.shape
    m_spd = 18.0 if mode != "noose_freeze" else 1.2
    scrolled = np.roll(np.roll(mist_tile, -int(t * m_spd) % tw, axis=1), -int(t * -2.0) % th, axis=0)
    sm_s = cv2.resize(scrolled, (LIGHT_W, LIGHT_H), interpolation=cv2.INTER_LINEAR)
    bc, bw = cam["mist_band"]
    sm_s *= np.exp(-((YY_NORM_S - bc) / bw) ** 2) * 1.35 * cam["mist_alpha"]
    sm_rgb = sm_s[:, :, None] * np.array(cam["mist_tint"], dtype=np.float32)[None, None, :]
    add_s += sm_rgb * (1.0 - small_f / 255.0)

    # Drifting forest pollen / cool threshold motes / Vrikasura dark amber embers
    m_mode, m_spd, m_str = cam["mote_mode"], cam["mote_speed"], cam["mote_strength"]
    p_canvas = np.zeros((LIGHT_H, LIGHT_W, 3), dtype=np.uint8)
    for bank, rad_scale, base_p in ((mid_pts, 0.34, 0.48), (fore_pts, 0.38, 0.32)):
        for pt in bank:
            if m_mode == "vrikasura_embers":
                px = (pt["x"] + t * pt["vx"] * 0.42 * m_spd + pt["sway"] * math.sin(t * pt["freq"] + pt["phase"])) % W
                py = (pt["y"] - t * (abs(pt["vy"]) * 1.65 + 22.0) * m_spd) % H
            else:
                px = (pt["x"] + t * pt["vx"] * m_spd + pt["sway"] * math.sin(t * pt["freq"] * max(0.15, m_spd) + pt["phase"])) % W
                py = (pt["y"] + t * pt["vy"] * m_spd) % H
            pulse = (base_p + 0.45 * (0.5 + 0.5 * math.sin(t * 2.2 + pt["phase"]))) * pt["b"] * m_str
            if m_mode == "pollen":
                col = (int(min(255, 118 * pulse)), int(min(255, 198 * pulse)), int(min(255, 245 * pulse)))
            elif m_mode == "cool_motes":
                col = (int(min(255, 185 * pulse)), int(min(255, 178 * pulse)), int(min(255, 162 * pulse)))
            else:
                col = (int(min(255, 38 * pulse)), int(min(255, 108 * pulse)), int(min(255, 245 * pulse)))
            cv2.circle(p_canvas, (int(px * 0.25), int(py * 0.25)), max(1, int(pt["r"] * rad_scale)), col, -1, cv2.LINE_AA)
    p_canvas = cv2.GaussianBlur(p_canvas, (0, 0), sigmaX=1.15).astype(np.float32)
    add_s += p_canvas * (1.0 - small_f / 255.0)

    # Upsample fused lighting layer ONCE and apply in SIMD uint8 OpenCV
    add_u8 = cv2.resize(np.clip(add_s, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    frame = cv2.add(frame, add_u8)

    # 5. Crisp verified glistening tear highlights (only where tears exist in landmarks)
    tears = lm.get("tears", [])
    if tears and mode in ("mother_tear_cu", "wide_family", "boy_asks", "father_confess", "comfort_wide", "devotion_wide", "fateful_day", "linga_refuge", "noose_freeze"):
        for ti, tr in enumerate(tears):
            su, sv = tr["start"]
            eu_t, ev_t = tr["end"]
            t_speed = 0.08 if mode == "noose_freeze" else 0.42
            prog = (t * t_speed + ti * 0.37) % 1.0
            tx, ty = map_norm_to_screen(
                su + (eu_t - su) * prog,
                sv + (ev_t - sv) * prog,
                zoom, cx, cy, angle, dx, dy,
            )
            if 10 < tx < W - 10 and 10 < ty < H - 10:
                a = math.sin(prog * math.pi) * 0.48 * float(tr.get("intensity", 0.8))
                ix, iy = int(tx), int(ty)
                cur_px = frame[iy, ix]
                col_tear = (
                    int(225.0 * a + float(cur_px[0]) * (1.0 - a)),
                    int(236.0 * a + float(cur_px[1]) * (1.0 - a)),
                    int(248.0 * a + float(cur_px[2]) * (1.0 - a)),
                )
                cv2.circle(frame, (ix, iy), 3, col_tear, -1, cv2.LINE_AA)

    # 6. Vignette + gentle caption scrim + organic 35mm grain (pure SIMD uint8!)
    frame = cv2.multiply(frame, vig_u8, scale=1.0 / 255.0)
    gpos, gneg = grain_bank[frame_idx % len(grain_bank)]
    frame = cv2.add(frame, gpos)
    frame = cv2.subtract(frame, gneg)
    return frame


# ---------------------------------------------------------------------------
# Stage 4: Picture Master Composition & Transitions
# ---------------------------------------------------------------------------
def make_render_ctx(timeline: dict, landmarks: dict):
    asset_keys = sorted({s["asset"] for s in timeline["scenes"]})
    imgs = {k: load_overscan_bgr(k) for k in asset_keys}
    animator = AshramAnimator(landmarks, asset_keys)
    lut_names = sorted({s["lut_a"] for s in timeline["scenes"]} | {s["lut_b"] for s in timeline["scenes"]})
    luts = {k: build_color_lut(k) for k in lut_names}
    seed = {"A": 51201, "B": 51202, "C": 51203}[timeline["part"].upper()]
    rng = np.random.default_rng(seed)
    mist_tile = make_mist_tile(rng)
    mid_pts, fore_pts = make_mote_bank(rng)
    vig_u8 = make_vignette_scrim_u8()
    # Compact split uint8 grain bank (8 frames * 2 * 2MB = 32MB, pure SIMD add/sub!)
    grain_bank = []
    for _ in range(8):
        g = rng.normal(0.0, 2.0, (H, W))
        gpos = np.clip(np.round(g), 0, 127).astype(np.uint8)
        gneg = np.clip(np.round(-g), 0, 127).astype(np.uint8)
        grain_bank.append((cv2.merge([gpos, gpos, gpos]), cv2.merge([gneg, gneg, gneg])))
    return imgs, animator, luts, mist_tile, mid_pts, fore_pts, vig_u8, grain_bank, landmarks


def compose_frame(f_idx: int, scenes: list, D: float, ctx) -> np.ndarray:
    imgs, animator, luts, mist_tile, mid_pts, fore_pts, vig_u8, grain_bank, landmarks = ctx
    t = f_idx / float(FPS)

    def get_scene(idx: int) -> np.ndarray:
        s = scenes[idx]
        u = max(0.0, min(1.0, (t - s["start"]) / max(s["duration"], 1e-6)))
        return render_scene_frame(
            s, imgs[s["asset"]], landmarks[s["asset"]], u, t,
            animator, luts, mist_tile, mid_pts, fore_pts,
            vig_u8, grain_bank, f_idx,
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
            a_g = 0.24 * bell
            glow = np.full_like(blend, (150, 204, 244))
            frame = cv2.addWeighted(blend, 1.0 - a_g, glow, a_g, 0.0)
        elif mode == "exhale_dissolve":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            frame = cv2.convertScaleAbs(blend, alpha=1.0 - 0.18 * bell, beta=0.0)
        elif mode == "divine_flash":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            a_f = 0.62 * (bell ** 1.35)
            flash = np.full_like(blend, (175, 224, 255))
            frame = cv2.addWeighted(blend, 1.0 - a_f, flash, a_f, 0.0)
        elif mode == "shadow_dip":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            frame = cv2.convertScaleAbs(blend, alpha=1.0 - 0.56 * bell, beta=0.0)
        elif mode == "wind_sweep":
            k = int(1 + 22 * bell)
            fa = h_motion_blur(get_scene(i - 1), k)
            fb = h_motion_blur(get_scene(i), k)
            blend = cv2.addWeighted(fa, 1.0 - w, fb, w, 0.0)
            a_h = 0.14 * bell
            haze = np.full_like(blend, (138, 174, 205))
            frame = cv2.addWeighted(blend, 1.0 - a_h, haze, a_h, 0.0)
        elif mode == "mist_dissolve":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            a_m = 0.26 * bell
            mist = np.full_like(blend, (142, 134, 122))
            frame = cv2.addWeighted(blend, 1.0 - a_m, mist, a_m, 0.0)
        elif mode == "sharp_cut":
            frame = cv2.convertScaleAbs(frame, alpha=1.0 - 0.16 * bell, beta=0.0)
        elif mode == "fade_through_black":
            if t < bt:
                k = ease_in_out((bt - t) / hw)
                frame = cv2.convertScaleAbs(get_scene(i - 1), alpha=k, beta=0.0)
            else:
                k = ease_in_out((t - bt) / hw)
                frame = cv2.convertScaleAbs(get_scene(i), alpha=k, beta=0.0)
        else:
            raise ValueError(f"Unknown transition_in mode: {mode}")

    if t < 0.45:
        frame = cv2.convertScaleAbs(frame, alpha=ease_out(t / 0.45), beta=0.0)
    elif t > D - 1.50:
        frame = cv2.convertScaleAbs(frame, alpha=ease_in_out(max(0.0, (D - t) / 1.50)), beta=0.0)
    return frame


def render_chunk(timeline: dict, landmarks: dict, f_start: int, f_end: int, out_path: Path):
    scenes = timeline["scenes"]
    D = float(timeline["duration"])
    ctx = make_render_ctx(timeline, landmarks)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "bgr24",
        "-video_size", f"{W}x{H}", "-framerate", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "19",
        "-g", str(FPS), "-keyint_min", str(FPS), "-sc_threshold", "0",
        "-pix_fmt", "yuv420p", "-video_track_timescale", "24000",
        str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None and proc.stderr is not None
    for f_idx in range(f_start, f_end):
        proc.stdin.write(compose_frame(f_idx, scenes, D, ctx).tobytes())
        done = f_idx - f_start + 1
        if done % 250 == 0 or f_idx + 1 == f_end:
            print(f"[Part {timeline['part']}] [{f_start}-{f_end}] {done}/{f_end - f_start} frames", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    if proc.wait() != 0:
        raise RuntimeError(f"Chunk {f_start}-{f_end} failed:\n{err}")


def render_picture(p_dir: Path, timeline: dict, landmarks: dict, workers: int = 1) -> Path:
    part_up = timeline["part"].upper()
    total_frames = int(timeline["total_frames"])
    out_pic = p_dir / f"exports/S02E01-{part_up}-picture-master.mp4"
    if workers <= 1:
        render_chunk(timeline, landmarks, 0, total_frames, out_pic)
        return out_pic

    chunk_dir = p_dir / "review/chunks"
    chunk_dir.mkdir(parents=True, exist_ok=True)
    step = math.ceil(total_frames / workers)
    jobs, procs = [], []
    for wi in range(workers):
        fs = wi * step
        fe = min(total_frames, fs + step)
        if fs >= fe:
            break
        cp = chunk_dir / f"chunk-{wi:02d}.mp4"
        jobs.append(cp)
        p = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()),
             "--part", timeline["part"].lower(),
             "--chunk", str(fs), str(fe), str(cp)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        procs.append((wi, p))
    failed = []
    for wi, p in procs:
        out, _ = p.communicate()
        print(f"--- Worker {wi} (rc={p.returncode}) ---\n{out.strip()}", flush=True)
        if p.returncode != 0:
            failed.append(wi)
    if failed:
        raise RuntimeError(f"Parallel chunk workers failed: {failed}")
    concat_txt = chunk_dir / "concat.txt"
    concat_txt.write_text("".join(f"file '{cp.resolve()}'\n" for cp in jobs), encoding="utf-8")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", "-movflags", "+faststart", out_pic], cwd=p_dir)
    for cp in jobs:
        cp.unlink(missing_ok=True)
    concat_txt.unlink(missing_ok=True)
    return out_pic


# ---------------------------------------------------------------------------
# Cover Thumbnail
# ---------------------------------------------------------------------------
def make_cover(p_dir: Path, timeline: dict) -> Path:
    part_up = timeline["part"].upper()
    cover_src = (p_dir / timeline["cover_base_image"]).resolve()
    if not cover_src.exists():
        raise FileNotFoundError(f"Missing cover base image: {cover_src}")
    im = ImageOps.fit(Image.open(cover_src), (W, H), method=Image.Resampling.LANCZOS)
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

    if part_up == "A":
        bgr = apply_bloom(bgr, 0.30, warm_only=True)
        bgr = cv2.LUT(bgr, build_color_lut("divine_dawn"))
    elif part_up == "B":
        bgr = apply_bloom(bgr, 0.18, warm_only=False)
        bgr = cv2.LUT(bgr, build_color_lut("yama_slate"))
    else:
        bgr = apply_bloom(bgr, 0.36, warm_only=True)
        bgr = cv2.LUT(bgr, build_color_lut("divine_gold"))

    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(H):
        if y < 290:
            d.line((0, y, W, y), fill=(8, 12, 16, int(192 * (1.0 - y / 290.0) ** 1.32)))
        if y >= 1180:
            d.line((0, y, W, y), fill=(8, 12, 16, int(228 * (y - 1180) / (H - 1180))))

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    f_br = ImageFont.truetype(BOLD_PATH, 38)
    f_cd = ImageFont.truetype(LATIN_PATH, 24)
    sd.text((76, 70), "കഥാനേരം", font=f_br, fill=(0, 0, 0, 200))
    sd.text((W - 84, 85), timeline["code_label"], font=f_cd, anchor="ra", fill=(0, 0, 0, 205))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3.8))
    ov = Image.alpha_composite(ov, sh)

    d = ImageDraw.Draw(ov)
    d.text((76, 68), "കഥാനേരം", font=f_br, fill="#EEE5D6")
    d.text((W - 84, 83), timeline["code_label"], font=f_cd, anchor="ra", fill="#E2C78E")
    d.line((76, 142, W - 84, 142), fill=(184, 148, 80, 170), width=2)

    # Fit title cleanly within 920px width
    title_txt = timeline["cover_title"]
    t_size = 82
    while t_size > 54 and ImageFont.truetype(BOLD_PATH, t_size).getlength(title_txt) > 920:
        t_size -= 4
    d.text((80, 1412), title_txt, font=ImageFont.truetype(BOLD_PATH, t_size), fill="#F6F0E4")

    sub_txt = timeline["cover_subtitle"]
    s_size = 34
    while s_size > 24 and ImageFont.truetype(FONT_PATH, s_size).getlength(sub_txt) > 920:
        s_size -= 2
    d.text((80, 1546), sub_txt, font=ImageFont.truetype(FONT_PATH, s_size), fill="#E6D6B7")

    ml_meta = ImageFont.truetype(FONT_PATH, 30)
    lat_meta = ImageFont.truetype(LATIN_PATH, 28)
    next_x = draw_mixed_text(d, (80, 1656), timeline["cover_meta_ml"], ml_meta, lat_meta, "#D4BB87", y_lat_offset=4)
    d.text((next_x, 1660), timeline["cover_meta_lat"], font=lat_meta, fill="#D4BB87")

    out = p_dir / f"exports/S02E01-{part_up}-cover.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(im, ov).convert("RGB").save(out, quality=94)
    return out


# ---------------------------------------------------------------------------
# Stage 5: Waveform Proofs, QA Frames, Contact Sheet & Validation
# ---------------------------------------------------------------------------
def make_waveform_proofs(p_dir: Path, nar_48k: Path, mix_wav: Path, placed_log: list) -> list:
    proof_dir = p_dir / "review/sfx-proof"
    proof_dir.mkdir(parents=True, exist_ok=True)
    voice = decode_audio_ffmpeg(nar_48k, channels=1, sr=SR)
    mix = decode_audio_ffmpeg(mix_wav, channels=1, sr=SR)

    # Pick 5 signature cues spanning the whole arc
    if len(placed_log) >= 5:
        idxs = [0, len(placed_log) // 4, len(placed_log) // 2, (3 * len(placed_log)) // 4, len(placed_log) - 1]
        chosen = [placed_log[i] for i in idxs]
    else:
        chosen = placed_log
    # Prefer hero moments if present
    preferred = {
        "A": ["A_C01_open_bell", "A_C06_shiva_impact", "A_C09_wind_stops", "A_C12_birth_chime", "A_C14_shadow_dip"],
        "B": ["B_C02_tear_breath", "B_C06_shrine_bell", "B_C08_cold_gust", "B_C10_yama_impact", "B_C15_cliff_riser"],
        "C": ["C_C01_freeze_drop", "C_C02_floor_tremor", "C_C04_lamp_flare", "C_C05_kalantaka_hit", "C_C14_vrikasura_riser"],
    }
    by_id = {c["id"]: c for c in placed_log}
    part_key = p_dir.name[-1].upper()
    if part_key in preferred and all(cid in by_id for cid in preferred[part_key]):
        chosen = [by_id[cid] for cid in preferred[part_key]]

    cw, ch = 960, 260
    fnt = ImageFont.truetype(LATIN_PATH, 16)
    summary = []
    for k, cue in enumerate(chosen, 1):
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
    return summary


def export_qa_and_validate(p_dir: Path, timeline: dict, nar_48k: Path, mix_wav: Path,
                           placed_log: list, gain_adj: float, true_dur: float, cap_stats: dict):
    part_up = timeline["part"].upper()
    cap_mp4 = p_dir / f"exports/S02E01-{part_up}-captioned.mp4"
    clean_mp4 = p_dir / f"exports/S02E01-{part_up}-clean.mp4"
    pic_mp4 = p_dir / f"exports/S02E01-{part_up}-picture-master.mp4"
    cover_jpg = p_dir / f"exports/S02E01-{part_up}-cover.jpg"
    srt_p = p_dir / f"exports/S02E01-{part_up}-captions-ml.srt"
    vtt_p = p_dir / f"exports/S02E01-{part_up}-captions-ml.vtt"
    voice_orig = p_dir / timeline["audio"]

    # Full decode check on clean & captioned MP4s
    for mp4 in (clean_mp4, cap_mp4):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "null", "-"],
                           capture_output=True, text=True)
        if r.returncode != 0 or r.stderr.strip():
            raise RuntimeError(f"Decode error in {mp4.name}: {r.stderr}")

    review_dir = p_dir / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    scenes = timeline["scenes"]
    tiles = []
    for idx, s in enumerate(scenes, 1):
        # Sample midpoint of each scene (for C02 dawn_flare sample peak flare ~23.0s)
        ts = 23.0 if s["id"] == "C02" else (s["start"] + s["end"]) * 0.5
        out = review_dir / f"qa-{idx:02d}_{s['id']}.png"
        run_ffmpeg(["-ss", f"{ts:.2f}", "-i", cap_mp4, "-frames:v", "1", out], cwd=p_dir)
        tile = cv2.resize(cv2.imread(str(out)), (300, 533), interpolation=cv2.INTER_AREA)
        cv2.putText(tile, f"{s['id']} {s['mode']}", (8, 520),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, (235, 224, 198), 2, cv2.LINE_AA)
        tiles.append(tile)

    # Extract 2 key transition frames per part
    tr_candidates = [s for s in scenes[1:] if s.get("transition_in") in ("divine_flash", "fade_through_black", "sharp_cut", "mist_dissolve", "wind_sweep")]
    if len(tr_candidates) < 2:
        tr_candidates = scenes[1:3]
    for s in tr_candidates[:2]:
        ts = float(s["start"])
        tr_out = review_dir / f"qa-tr_{s['transition_in']}_{s['id']}.png"
        run_ffmpeg(["-ss", f"{ts:.2f}", "-i", cap_mp4, "-frames:v", "1", tr_out], cwd=p_dir)

    # Contact sheet grid (4 columns)
    cols = 4
    rows = math.ceil(len(tiles) / cols)
    pad_tile = np.zeros_like(tiles[0])
    while len(tiles) < rows * cols:
        tiles.append(pad_tile)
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
    proof_summary = make_waveform_proofs(p_dir, nar_48k, mix_wav, placed_log)

    to_hash = [cap_mp4, clean_mp4, pic_mp4, srt_p, vtt_p, cover_jpg, p_dir / "assets/branding-overlay.png", voice_orig]
    sums = [f"{sha256_file(x)}  {x.relative_to(p_dir)}" for x in to_hash]
    (review_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    report = {
        "episode": "S02E01",
        "part": part_up,
        "code_label": timeline["code_label"],
        "footer_title": timeline["footer_title"],
        "recording_source": str(voice_orig.relative_to(p_dir)),
        "recording_sha256": sha256_file(voice_orig),
        "recording_true_duration_sec": round(true_dur, 3),
        "duration_seconds": float(probe["format"]["duration"]),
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
        "captions": cap_stats,
        "sfx_cue_count": len(placed_log),
        "waveform_proofs": proof_summary,
        "branding": f"Ep 3/4/5 signature കഥാനേരം header/footer ({timeline['code_label']}, {timeline['footer_title']})",
        "full_decode_errors": 0,
        "placed_sfx": placed_log,
    }
    (review_dir / "validation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="S02E01 Markandeya multipart rendering engine")
    ap.add_argument("--part", choices=["a", "b", "c"], required=True)
    ap.add_argument("--chunk", nargs=3, metavar=("START", "END", "OUT"))
    ap.add_argument("--smoke-test", action="store_true")
    ap.add_argument("--reuse-audio", action="store_true")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--cover-only", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()

    p_dir, timeline, landmarks = load_part_config(args.part)
    part_up = timeline["part"].upper()
    D = float(timeline["duration"])

    if args.chunk:
        render_chunk(timeline, landmarks, int(args.chunk[0]), int(args.chunk[1]), Path(args.chunk[2]))
        return

    if args.cover_only:
        c = make_cover(p_dir, timeline)
        print(f"Cover updated: {c}", flush=True)
        return

    if args.smoke_test:
        print(f"=== Smoke testing S02E01 Part {part_up} ({timeline['code_label']}) ===", flush=True)
        brand_p = build_branding_overlay(p_dir, timeline)
        srt_p, vtt_p, ass_p, cap_stats = build_captions(p_dir, timeline)
        cover_p = make_cover(p_dir, timeline)
        ctx = make_render_ctx(timeline, landmarks)
        scenes = timeline["scenes"]
        pts = [0, int(D * FPS) - 1]
        for s in scenes:
            mid = (int(s["start_frame"]) + int(s["end_frame"])) // 2
            pts.append(mid)
            if s["start_frame"] > 0:
                pts.append(int(s["start_frame"]))
        pts = sorted(set(max(0, min(int(timeline["total_frames"]) - 1, p)) for p in pts))
        for fi in pts:
            fr = compose_frame(fi, scenes, D, ctx)
            assert fr.shape == (H, W, 3) and fr.dtype == np.uint8
        print(
            f"SMOKE TEST PASSED Part {part_up}: {len(pts)} frames ok | "
            f"captions={cap_stats} | branding={brand_p.name} | cover={cover_p.name}",
            flush=True,
        )
        return

    print(f"=== Stage 1 (Part {part_up}): Branding, captions & cover ===", flush=True)
    brand_png = p_dir / "assets/branding-overlay.png"
    ass_p = p_dir / "source/captions.ass"
    mix_wav = p_dir / f"audio/S02E01-{part_up}-mix.wav"
    nar_48k = p_dir / f"audio/S02E01-{part_up}-narration-48k.wav"
    cover_jpg = p_dir / f"exports/S02E01-{part_up}-cover.jpg"

    if (not args.audio_only and args.reuse_audio
            and brand_png.exists() and ass_p.exists() and mix_wav.exists()
            and nar_48k.exists() and cover_jpg.exists()):
        _, _, _, cap_stats = build_captions(p_dir, timeline)
        placed_log = json.loads((p_dir / "source/sfx-cues.json").read_text(encoding="utf-8"))["cues"]
        gain_adj = 0.0
        _, true_dur = read_wav_pcm_48k(p_dir / timeline["audio"])
        print(f"Reusing Stage 1 & 2 audio/branding/cover for Part {part_up}", flush=True)
    else:
        brand_png = build_branding_overlay(p_dir, timeline)
        srt_p, vtt_p, ass_p, cap_stats = build_captions(p_dir, timeline)
        cover_jpg = make_cover(p_dir, timeline)
        print(f"Ready: {brand_png.name}, {srt_p.name}, {vtt_p.name}, {ass_p.name}, {cover_jpg.name}", flush=True)
        print(f"Captions audit: {json.dumps(cap_stats, ensure_ascii=False)}", flush=True)

        print(f"=== Stage 2 (Part {part_up}): Lossless 48 kHz narration + forest ambience + CC0 SFX ===", flush=True)
        mix_wav, nar_48k, placed_log, gain_adj, true_dur = build_audio(p_dir, timeline)
        sm = measure_ebur128(mix_wav, mono=False)
        mm = measure_ebur128(mix_wav, mono=True)
        print(
            f"Ready: {mix_wav.name} | nar={true_dur:.2f}s | {len(placed_log)} SFX cues | "
            f"cal={gain_adj:+.2f} dB | stereo={sm} | mono={mm}",
            flush=True,
        )
        if args.audio_only:
            make_waveform_proofs(p_dir, nar_48k, mix_wav, placed_log)
            return

    print(f"=== Stage 3 (Part {part_up}): Rendering {timeline['total_frames']} frames (workers={args.workers}) ===", flush=True)
    pic_mp4 = render_picture(p_dir, timeline, landmarks, workers=args.workers)

    print(f"=== Stage 4 (Part {part_up}): Muxing clean & captioned MP4s ===", flush=True)
    brand_fc = (
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.55:alpha=1,"
        f"fade=t=out:st={D - 1.50:.3f}:d=1.50:alpha=1[br];"
        f"[0:v][br]overlay=0:0:format=auto"
    )
    for captioned in (False, True):
        out_name = f"S02E01-{part_up}-captioned.mp4" if captioned else f"S02E01-{part_up}-clean.mp4"
        vf_tail = f",ass={ass_p.relative_to(p_dir)}[v]" if captioned else "[v]"
        run_ffmpeg(
            ["-i", pic_mp4,
             "-loop", "1", "-framerate", str(FPS), "-t", f"{D:.6f}", "-i", brand_png,
             "-i", mix_wav,
             "-filter_complex", brand_fc + vf_tail,
             "-map", "[v]", "-map", "2:a:0",
             "-t", f"{D:.6f}",
             "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
             "-movflags", "+faststart",
             p_dir / "exports" / out_name],
            cwd=p_dir,
        )
        print(f"Muxed {out_name}", flush=True)

    print(f"=== Stage 5 (Part {part_up}): Decode check, QA frames, proofs & validation ===", flush=True)
    report = export_qa_and_validate(p_dir, timeline, nar_48k, mix_wav, placed_log, gain_adj, true_dur, cap_stats)
    print(json.dumps({k: v for k, v in report.items() if k != "placed_sfx"}, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
