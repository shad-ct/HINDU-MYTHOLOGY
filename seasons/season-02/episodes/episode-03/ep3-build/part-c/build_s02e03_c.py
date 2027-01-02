#!/usr/bin/env python3
"""S02E03 Part C (S02E03-C: വിഷത്തിൽനിന്ന് അമൃതത്തിലേക്കുള്ള പാലം) Engine.

Builds strictly inside ep3-build/part-c/ without modifying originals, other parts,
production/assets/, finish/, AGENTS.md, or planning/.

Audio Standard (2027-01-01):
- ZERO synthetic noise beds, ZERO wind-only loops, ZERO rejected tracks (#184/#205/#525).
- Scene-scored epic music assembled via 2.2s equal-power cosine crossfades from
  approved Mixkit cues (#21, #127, #587, #614), RMS-leveled, vocal-clarity EQ,
  normalized to -35.0 LUFS pre-duck, sidechain-ducked (threshold=0.025, ratio=6).
- Sparse CC0 1.0 one-shot SFX placed strictly in measured breath pauses.
- Stereo 48 kHz master calibrated to -16.0 LUFS, TP <= -2.0 dBFS (stereo + mono).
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
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import ndimage, signal

cv2.setNumThreads(2)

P_DIR = Path(__file__).resolve().parent         # .../ep3-build/part-c
EP_DIR = P_DIR.parent.parent                    # .../episode-03
REPO_ROOT = EP_DIR.parents[3]                   # .../HINDU MYTHOLOGY
ASSETS_DIR = EP_DIR / "production/assets"
TAGGED_PATH = EP_DIR / "parts/PART_C_TAGGED.txt"
SFX_ROOT = Path.home() / ".gemini/config/skills/sound-effects/sfx"
SFX_MANIFEST = SFX_ROOT / "manifest.json"

FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf"
LATIN_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W, H, FPS, SR = 1080, 1920, 24, 48000
OVR_W, OVR_H = 1296, 2304     # 1.20x overscan canvas
GRID_W, GRID_H = 216, 384     # 1/6 res smooth C1 warp displacement grid
LIGHT_W, LIGHT_H = 270, 480   # 1/4 res atmospheric lighting accumulator
CAPTION_BASE_SIZE = 48
CAPTION_MAX_WIDTH = 840

YY_S, XX_S = np.mgrid[0:LIGHT_H, 0:LIGHT_W].astype(np.float32)
YY_NORM_S = np.linspace(0.0, 1.0, LIGHT_H, dtype=np.float32)[:, None]
ML_RUN_RE = re.compile(r"([\u0D00-\u0D7F\u200c\u200d]+)")


# ---------------------------------------------------------------------------
# General Helpers
# ---------------------------------------------------------------------------
def run_ffmpeg(args, cwd: Path = P_DIR):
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


def draw_mixed_text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str,
                    ml_font: ImageFont.FreeTypeFont, lat_font: ImageFont.FreeTypeFont,
                    fill, y_lat_offset: int = 3) -> float:
    x, y = float(xy[0]), float(xy[1])
    for part in ML_RUN_RE.split(text):
        if not part:
            continue
        is_ml = bool(ML_RUN_RE.fullmatch(part))
        fnt = ml_font if is_ml else lat_font
        draw.text((x, y if is_ml else y + y_lat_offset), part, font=fnt, fill=fill)
        x += float(fnt.getlength(part))
    return x


def read_wav_pcm_48k(path: Path, mono_out: bool = True) -> tuple[np.ndarray, float]:
    """Read raw PCM WAV frames cleanly via Python wave (ignores bad byterate headers)."""
    with wave.open(str(path), "rb") as w:
        nch = w.getnchannels()
        sw = w.getsampwidth()
        fr = w.getframerate()
        raw = w.readframes(w.getnframes())
    if sw == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width {sw} bytes in {path}")
    if nch > 1:
        data = data.reshape(-1, nch)
        if mono_out:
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


def active_rms(mono: np.ndarray, pct: float = 20.0) -> float:
    blk = 2048
    n = len(mono) // blk
    if n < 2:
        return float(np.sqrt(np.mean(mono * mono))) + 1e-9
    frames = mono[:n * blk].reshape(n, blk)
    e = np.mean(frames * frames, axis=1)
    thr = np.percentile(e, pct)
    act = e[e >= thr]
    return float(np.sqrt(np.mean(act))) + 1e-9 if len(act) else float(np.sqrt(np.mean(e))) + 1e-9


def measure_anti_noise_qa(music_wav: Path, nar_48k: Path) -> dict:
    """Verify music stem is genuinely melodic/harmonic (not white noise) & well below voice."""
    m_data, _ = read_wav_pcm_48k(music_wav, mono_out=True)
    v_data, _ = read_wav_pcm_48k(nar_48k, mono_out=True)

    f, _t, Zxx = signal.stft(m_data, fs=SR, nperseg=2048, noverlap=1024)
    mag2 = np.abs(Zxx) ** 2 + 1e-18
    fr_e = np.mean(mag2, axis=0)
    act = fr_e > np.percentile(fr_e, 15)
    gm = np.exp(np.mean(np.log(mag2[:, act]), axis=0))
    am = np.mean(mag2[:, act], axis=0)
    med_flat = float(np.median(gm / am))
    hf_ratio = float(np.sum(mag2[f > 4500.0][:, act]) / np.sum(mag2[:, act]))

    hop = int(0.02 * SR)
    n_f = min(len(v_data), len(m_data)) // hop
    vf = v_data[:n_f * hop].reshape(n_f, hop)
    mf = m_data[:n_f * hop].reshape(n_f, hop)
    v_rms = np.sqrt(np.mean(vf * vf, axis=1))
    m_rms = np.sqrt(np.mean(mf * mf, axis=1))
    sp_mask = (20.0 * np.log10(np.maximum(v_rms, 1e-8))) > -35.0
    v_act_db = float(20.0 * np.log10(np.sqrt(np.mean(v_rms[sp_mask] ** 2)) + 1e-9))
    m_act_db = float(20.0 * np.log10(np.sqrt(np.mean(m_rms[sp_mask] ** 2)) + 1e-9))
    sep_db = v_act_db - m_act_db
    music_ebur = measure_ebur128(music_wav, mono=False)

    return {
        "music_stem_ebur128": music_ebur,
        "music_stem_median_spectral_flatness": round(med_flat, 6),
        "flatness_threshold_max": 0.03,
        "flatness_pass": med_flat < 0.03,
        "music_stem_hf_gt4500_ratio": round(hf_ratio, 5),
        "music_stem_hf_gt4500_pct": round(hf_ratio * 100.0, 2),
        "active_speech_voice_rms_dbfs": round(v_act_db, 2),
        "active_speech_music_rms_dbfs_pre_duck": round(m_act_db, 2),
        "active_speech_voice_over_music_db": round(sep_db, 2),
        "min_required_separation_db": 16.0,
        "separation_pass": sep_db >= 16.0,
    }


def load_configs():
    timeline = json.loads((P_DIR / "source/timeline.json").read_text(encoding="utf-8"))
    landmarks = json.loads((P_DIR / "source/landmarks_verified.json").read_text(encoding="utf-8"))
    music_plan = json.loads((P_DIR / "source/music-plan.json").read_text(encoding="utf-8"))
    sfx_plan = json.loads((P_DIR / "source/sfx-cues.json").read_text(encoding="utf-8"))
    return timeline, landmarks, music_plan, sfx_plan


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
# Stage 1: Signature Branding, Multi-line Adaptive Malayalam Captions & Cover
# ---------------------------------------------------------------------------
def build_branding_overlay(timeline: dict) -> Path:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(H):
        alpha = int(202 * max(0.0, (y - 1190) / (H - 1190)) ** 1.15)
        if y < 300:
            alpha = max(alpha, int(198 * (1.0 - y / 300.0) ** 1.24))
        if alpha > 0:
            d.line((0, y, W, y), fill=(13, 20, 20, alpha))

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    f_brand = ImageFont.truetype(BOLD_PATH, 36)
    f_code = ImageFont.truetype(LATIN_PATH, 22)
    f_title = ImageFont.truetype(FONT_PATH, 27)
    code_label = timeline["code_label"]
    footer_title = timeline["footer_title"]

    sd.text((70, 67), "കഥാനേരം", font=f_brand, fill=(0, 0, 0, 195))
    sd.text((W - 90, 82), code_label, font=f_code, anchor="ra", fill=(0, 0, 0, 200))
    sd.text((W // 2, 1782), footer_title, font=f_title, anchor="mm", fill=(0, 0, 0, 190))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3.6))
    im = Image.alpha_composite(im, sh)

    d = ImageDraw.Draw(im)
    d.text((70, 65), "കഥാനേരം", font=f_brand, fill="#EEE5D6")
    d.text((W - 90, 80), code_label, font=f_code, anchor="ra", fill="#D1B37C")
    d.line((72, 142, W - 90, 142), fill=(184, 148, 80, 175), width=2)
    d.text((W // 2, 1780), footer_title, font=f_title, anchor="mm", fill="#CDB88D")

    out = P_DIR / "assets/branding-overlay.png"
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
    words = text.split()
    if not words:
        return [text], CAPTION_BASE_SIZE, 0.0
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
    cues = json.loads((P_DIR / "source/phrase-timing.json").read_text(encoding="utf-8"))
    tagged_raw = TAGGED_PATH.read_text(encoding="utf-8")
    expected_norm = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tagged_raw)).strip()
    actual_norm = re.sub(r"\s+", " ", " ".join(c["text"] for c in cues)).strip()
    if expected_norm != actual_norm:
        raise ValueError(
            f"Caption mismatch vs {TAGGED_PATH.name}!\n"
            f"Expected: {expected_norm[:240]}\nActual:   {actual_norm[:240]}"
        )

    exports = P_DIR / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    srt_blocks = [
        f"{i}\n{clock(c['start'], 'srt')} --> {clock(c['end'], 'srt')}\n{c['text']}\n"
        for i, c in enumerate(cues, 1)
    ]
    srt_text = "\n".join(srt_blocks)
    srt_path = exports / "S02E03-C-malayalam.srt"
    vtt_path = exports / "S02E03-C-malayalam.vtt"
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
        body = "\\N".join(lines)
        events.append(
            f"Dialogue: 0,{clock(c['start'], 'ass')},{clock(c['end'], 'ass')},Default,,0,0,0,,"
            f"{{\\fad(140,120){fs_tag}\\fscx96\\fscy96\\t(0,170,\\fscx100\\fscy100)}}{body}"
        )

    ass_path = P_DIR / "source/captions.ass"
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    stats = {
        "verbatim_match": True,
        "cue_count": len(cues),
        "char_count": len(actual_norm),
        "max_line_px": round(max_line_px, 1),
        "max_allowed_px": CAPTION_MAX_WIDTH,
        "max_lines": max_lines,
        "min_font_size": min_fs,
        "stepdown_cues": stepdown_count,
        "overflow_lines": overflow_count,
    }
    if overflow_count > 0:
        raise RuntimeError(f"Caption overflow detected: {stats}")
    return srt_path, vtt_path, ass_path, stats


# ---------------------------------------------------------------------------
# Stage 2: Epic Music Assembly (NO White Noise!), Sparse CC0 SFX & Mastering
# ---------------------------------------------------------------------------
def build_epic_music_bed(music_plan: dict, D: float) -> tuple[Path, dict]:
    """Assemble approved Mixkit cues with 2.2s equal-power cosine crossfades & EQ."""
    N = int(round(D * SR))
    bed = np.zeros((N, 2), dtype=np.float32)
    xfade_sec = float(music_plan["crossfade_sec"])
    xfade_n = int(round(xfade_sec * SR))
    segs = music_plan["segments"]
    seg_log = []

    for idx, seg in enumerate(segs):
        src = REPO_ROOT / seg["file"]
        if not src.exists():
            raise FileNotFoundError(f"Missing approved music cue: {src}")
        clip = decode_audio_ffmpeg(src, channels=2, sr=SR)
        off_n = int(round(float(seg.get("src_offset_sec", 0.0)) * SR))
        t0 = float(seg["timeline_start"])
        t1 = min(D, float(seg["timeline_end"]))
        want_n = int(round((t1 - t0) * SR))
        if off_n + want_n > len(clip):
            raise RuntimeError(
                f"Music cue {seg['cue_id']} too short: need {want_n/SR:.2f}s at off {off_n/SR:.2f}s, have {len(clip)/SR:.2f}s"
            )
        piece = clip[off_n:off_n + want_n].copy()
        del clip

        mono = piece.mean(axis=1)
        cur_rms = active_rms(mono, pct=20.0)
        tgt_rms = db_to_lin(float(seg["target_rms_dbfs"]))
        gain = min(tgt_rms / cur_rms, 4.5)
        piece *= gain

        if idx > 0:
            fi = min(xfade_n, len(piece) // 3)
            u = np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
            piece[:fi] *= np.sin(0.5 * math.pi * u)
        else:
            fi = min(int(0.95 * SR), len(piece) // 4)
            u = np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
            piece[:fi] *= (0.5 - 0.5 * np.cos(math.pi * u))

        if idx < len(segs) - 1:
            fo = min(xfade_n, len(piece) // 3)
            u = np.linspace(0.0, 1.0, fo, dtype=np.float32)[:, None]
            piece[-fo:] *= np.cos(0.5 * math.pi * u)
        else:
            fo = min(int(2.20 * SR), len(piece) // 2)
            u = np.linspace(0.0, 1.0, fo, dtype=np.float32)[:, None]
            piece[-fo:] *= np.cos(0.5 * math.pi * u)

        i0 = int(round(t0 * SR))
        i1 = min(N, i0 + len(piece))
        bed[i0:i1] += piece[:i1 - i0]
        seg_log.append({
            **seg,
            "applied_gain_db": round(20.0 * math.log10(gain), 2),
            "actual_duration_sec": round((i1 - i0) / SR, 3),
        })
        del piece, mono

    audio_dir = P_DIR / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    raw_bed = audio_dir / "S02E03-C-music-bed-raw.wav"
    eq_bed = audio_dir / "S02E03-C-music-bed-eq.wav"
    final_bed = audio_dir / "S02E03-C-music-bed.wav"
    write_wav_pcm16(raw_bed, bed, SR)
    del bed
    gc.collect()

    eq_filter = music_plan["eq_filter"]
    run_ffmpeg(["-i", raw_bed, "-af", eq_filter, "-ar", str(SR), "-c:a", "pcm_s16le", eq_bed])
    meas = measure_ebur128(eq_bed, mono=False)
    target_lufs = float(music_plan["target_pre_duck_lufs"])
    gain_db = target_lufs - meas.get("integrated_lufs", target_lufs)
    run_ffmpeg([
        "-i", eq_bed,
        "-af", f"volume={gain_db:.2f}dB,alimiter=limit=0.89:level=0:attack=4:release=60",
        "-ar", str(SR), "-c:a", "pcm_s16le", final_bed,
    ])
    raw_bed.unlink(missing_ok=True)
    eq_bed.unlink(missing_ok=True)
    final_meas = measure_ebur128(final_bed, mono=False)
    return final_bed, {
        "eq_filter": eq_filter,
        "normalization_gain_db": round(gain_db, 2),
        "pre_duck_ebur128": final_meas,
        "segments": seg_log,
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
                        "creator": e.get("creator"),
                        "title": e.get("title"),
                        "attribution": e.get("attribution") or e.get("credit") or e["file"],
                        "source_url": e.get("source_url", ""),
                        "manifest_section": section,
                    }
    return lookup


def resample_pitch_rate(clip: np.ndarray, pitch_rate: float) -> np.ndarray:
    if abs(pitch_rate - 1.0) < 1e-3:
        return clip
    rate = float(pitch_rate)
    if rate > 1.0:
        clip = butter_filter(clip, (SR * 0.45) / rate, btype="lowpass", order=2)
    frac = Fraction(1.0 / rate).limit_denominator(80)
    return signal.resample_poly(clip, frac.numerator, frac.denominator, axis=0).astype(np.float32)


def build_audio(timeline: dict, music_plan: dict, sfx_plan: dict) -> dict:
    D = float(timeline["duration"])
    N = int(round(D * SR))
    audio_dir = P_DIR / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    voice_orig = P_DIR / timeline["audio"]
    voice_pcm, true_dur = read_wav_pcm_48k(voice_orig, mono_out=True)
    nar_48k = audio_dir / "S02E03-C-narration-48k.wav"
    write_wav_pcm16(nar_48k, voice_pcm, SR)
    del voice_pcm

    music_bed, music_info = build_epic_music_bed(music_plan, D)

    anti_noise = measure_anti_noise_qa(music_bed, nar_48k)
    print(f"Music stem anti-noise QA: {json.dumps(anti_noise, indent=2)}", flush=True)
    if not anti_noise["flatness_pass"]:
        raise RuntimeError(f"Music stem flatness failed (<0.03): {anti_noise}")
    if not anti_noise["separation_pass"]:
        raise RuntimeError(f"Voice-over-music separation failed (>=16 dB): {anti_noise}")

    lookup = load_sfx_license_lookup()
    sfx_bus = np.zeros((N, 2), dtype=np.float32)
    placed_log = []
    used_files = set()

    credits = [
        "S02E03 Part C (S02 / E03C — വിഷത്തിൽനിന്ന് അമൃതത്തിലേക്കുള്ള പാലം) Audio Credits",
        "=" * 78,
        f"Narration: User-supplied original WAV preserved byte-for-byte in audio/recordings/S02E03-C-narration-original.wav (true duration {true_dur:.2f}s @ 24 kHz PCM, polyphase upsampled to 48 kHz; header byterate=96000 quirk bypassed).",
        f"Master Timeline: {D:.3f}s (includes {timeline['tail_pad_sec']:.3f}s epilogue tail pad so the Ganga-descent cliffhanger question resolves cleanly before fade-out).",
        "",
        "Background Music (NO white/pink/brown-noise beds, NO wind loops, NO #184/#205/#525):",
        f"  License: {music_plan['license']}",
        "  Allowed: YouTube (incl. monetized), Instagram, TikTok, podcasts, social media. No Content ID registration or standalone redistribution.",
        f"  Processing: 2.2s equal-power cosine crossfades | EQ: {music_plan['eq_filter']} | Pre-duck norm: {music_info['pre_duck_ebur128'].get('integrated_lufs')} LUFS | Sidechain: {music_plan['sidechain']}",
        "",
        "  Cue Timeline:",
    ]
    for s in music_info["segments"]:
        credits.append(
            f"    - {s['timeline_start']:6.2f}s-{s['timeline_end']:6.2f}s | {s['cue_id']} (Mixkit #{s['source_mixkit_id']} '{s['source_title']}' by {s['source_artist']}, off={s['src_offset_sec']}s, gain={s['applied_gain_db']:+.2f} dB) — {s['story_beat']}"
        )
    credits += [
        "",
        "Sparse CC0 1.0 One-Shot SFX (via sound-effects skill manifest.json; CC0 requires no credit, logged for provenance):",
    ]

    for cue in sfx_plan["cues"]:
        rel = cue["file"]
        src = SFX_ROOT / rel
        if not src.exists():
            raise FileNotFoundError(f"Missing CC0 SFX: {src}")
        meta = lookup.get(rel, {})
        if "CC0" not in str(meta.get("license", "")):
            raise RuntimeError(f"SFX {rel} is not verified CC0: {meta}")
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

        fin = min(int(0.018 * SR), max(1, len(clip) // 4))
        clip[:fin] *= np.linspace(0.0, 1.0, fin, dtype=np.float32)[:, None]
        fout = min(int(float(cue.get("fade_out_sec", 0.12)) * SR), max(1, len(clip) // 2))
        clip[-fout:] *= np.linspace(1.0, 0.0, fout, dtype=np.float32)[:, None]
        clip *= db_to_lin(float(cue["gain_db"]))

        mono = np.mean(np.abs(clip), axis=1)
        mx = max(float(np.max(mono)), 1e-6)
        peak_idx = int(np.argmax(mono))
        onset_idx = int(np.argmax(mono >= 0.10 * mx))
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

        placed_log.append({
            **cue,
            "start_sec": round(di0 / SR, 3),
            "end_sec": round(di1 / SR, 3),
            "peak_sec": round((start + peak_idx) / SR, 3),
            "license": meta.get("license"),
        })
        if rel not in used_files:
            used_files.add(rel)
            credits.append(f"  - [{rel}] ({meta.get('license')}) {meta.get('attribution')} {meta.get('source_url', '')}".strip())

    sfx_path = audio_dir / "S02E03-C-sfx-stem.wav"
    write_wav_pcm16(sfx_path, sfx_bus, SR)
    del sfx_bus
    gc.collect()
    (P_DIR / "review").mkdir(parents=True, exist_ok=True)
    (P_DIR / "review/CREDITS-sfx.txt").write_text("\n".join(credits) + "\n", encoding="utf-8")

    raw_mix = audio_dir / "S02E03-C-mix-raw.wav"
    mix_path = audio_dir / "S02E03-C-mix.wav"
    graph = (
        f"[0:a]aresample={SR},aformat=channel_layouts=stereo,"
        f"apad,atrim=0:{D:.6f},highpass=f=70,"
        f"acompressor=threshold=-20dB:ratio=2.4:attack=8:release=140:makeup=2.2dB,"
        f"asplit=3[v_main][v_key_m][v_key_s];"
        f"[1:a]aresample={SR},atrim=0:{D:.6f}[m];"
        f"[m][v_key_m]sidechaincompress={music_plan['sidechain']}[m_duck];"
        f"[2:a]aresample={SR},atrim=0:{D:.6f}[s];"
        f"[s][v_key_s]sidechaincompress=threshold=0.032:ratio=2.5:attack=6:release=260[s_duck];"
        f"[v_main][m_duck][s_duck]amix=inputs=3:normalize=0,"
        f"afade=t=out:st={D - 0.55:.3f}:d=0.55,"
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
        lim = 0.65 if attempt == 0 else (0.60 if attempt == 1 else 0.56)
        tmp_out = audio_dir / f"S02E03-C-mix-pass{attempt}.wav"
        run_ffmpeg([
            "-i", src_in,
            "-af", f"volume={gain_step:.2f}dB,alimiter=limit={lim:.2f}:level=0:attack=3:release=40",
            "-ar", str(SR), "-c:a", "pcm_s16le", tmp_out,
        ])
        chk = measure_ebur128(tmp_out, mono=False)
        if abs(chk.get("integrated_lufs", -16.0) + 16.0) <= 0.25 and chk.get("true_peak_dbfs", -9.0) <= -2.1:
            tmp_out.replace(mix_path)
            for k in range(attempt):
                (audio_dir / f"S02E03-C-mix-pass{k}.wav").unlink(missing_ok=True)
            break
        if attempt == 2:
            tmp_out.replace(mix_path)
            for k in range(attempt):
                (audio_dir / f"S02E03-C-mix-pass{k}.wav").unlink(missing_ok=True)
        else:
            src_in = tmp_out
    raw_mix.unlink(missing_ok=True)

    return {
        "nar_48k": nar_48k,
        "music_bed": music_bed,
        "mix_wav": mix_path,
        "true_dur": true_dur,
        "gain_adj_db": round(total_gain, 2),
        "music_info": music_info,
        "anti_noise_qa": anti_noise,
        "placed_sfx": placed_log,
        "mix_stereo_ebur128": measure_ebur128(mix_path, mono=False),
        "mix_mono_ebur128": measure_ebur128(mix_path, mono=True),
    }


# ---------------------------------------------------------------------------
# Stage 3: Progressive Story-Arc LUTs, Atmosphere & C1 cv2.remap Rig
# ---------------------------------------------------------------------------
def build_color_lut(profile: str) -> np.ndarray:
    x = np.linspace(0.0, 1.0, 256, dtype=np.float32)

    def sc(v, st=0.16, g=1.0, lift=0.0):
        v = np.clip(v, 0.0, 1.0) ** g
        s = v - st * np.sin(2.0 * np.pi * v) / (2.0 * np.pi)
        return np.clip(lift + s * (1.0 - lift), 0.0, 1.0)

    if profile == "kailasa_starlit_dawn":
        b = sc(x * 1.04, 0.17, 1.03, 0.022) + 0.044 * (1.0 - x * 0.40)
        g = sc(x * 0.99, 0.16, 1.02, 0.015) + 0.010 * (1.0 - x)
        r = sc(x * 0.95, 0.16, 1.02, 0.012) + 0.016 * (x ** 1.70)
    elif profile == "cool_clear_morning":
        b = sc(x * 1.02, 0.16, 1.01, 0.020) + 0.030 * (1.0 - x * 0.45)
        g = sc(x * 1.01, 0.15, 0.99, 0.016) + 0.012 * x * (1.0 - x)
        r = sc(x * 0.99, 0.15, 0.99, 0.014) + 0.022 * (x ** 1.55)
    elif profile == "tender_dawn_gold":
        b = sc(x * 0.96, 0.15, 1.00, 0.016) + 0.014 * (1.0 - x) ** 1.7
        g = sc(x * 1.01, 0.15, 0.98, 0.014) + 0.018 * x * (1.0 - x)
        r = sc(x * 1.05, 0.16, 0.95, 0.014) + 0.034 * (x ** 1.38)
    elif profile == "mythic_ocean_blue":
        b = sc(x * 1.06, 0.17, 0.98, 0.018) + 0.036 * (1.0 - x * 0.35)
        g = sc(x * 1.02, 0.16, 0.97, 0.014) + 0.016 * x * (1.0 - x)
        r = sc(x * 0.98, 0.16, 0.99, 0.010) + 0.024 * (x ** 1.55)
    elif profile == "mythic_ocean_gold":
        b = sc(x * 1.00, 0.16, 0.99, 0.016) + 0.016 * (1.0 - x) ** 1.6
        g = sc(x * 1.02, 0.15, 0.96, 0.014) + 0.022 * x * (1.0 - x)
        r = sc(x * 1.05, 0.16, 0.94, 0.012) + 0.038 * (x ** 1.35)
    elif profile == "radiant_treasure_gold":
        b = sc(x * 0.95, 0.15, 0.99, 0.014) + 0.006 * (1.0 - x) ** 1.9
        g = sc(x * 1.02, 0.15, 0.95, 0.014) + 0.026 * x * (1.0 - x)
        r = sc(x * 1.07, 0.16, 0.93, 0.014) + 0.044 * (x ** 1.26)
    elif profile == "celestial_lotus_glow":
        b = sc(x * 0.97, 0.14, 0.99, 0.018) + 0.016 * (1.0 - x) ** 1.5
        g = sc(x * 1.02, 0.14, 0.96, 0.016) + 0.024 * x * (1.0 - x)
        r = sc(x * 1.08, 0.15, 0.92, 0.016) + 0.048 * (x ** 1.24)
    elif profile == "golden_amber_rivalry":
        b = sc(x * 0.91, 0.19, 1.02, 0.012) - 0.012 * x * x
        g = sc(x * 0.99, 0.18, 0.99, 0.010) + 0.018 * x * (1.0 - x)
        r = sc(x * 1.08, 0.19, 0.94, 0.012) + 0.048 * (x ** 1.28)
    elif profile == "tense_amber_shadow":
        b = sc(x * 0.90, 0.22, 1.08, 0.014) + 0.010 * (1.0 - x)
        g = sc(x * 0.94, 0.21, 1.06, 0.010) + 0.008 * x * (1.0 - x)
        r = sc(x * 1.04, 0.22, 1.00, 0.010) + 0.036 * (x ** 1.45)
    elif profile == "reflective_blue_gold":
        b = sc(x * 1.02, 0.16, 1.01, 0.018) + 0.024 * (1.0 - x * 0.40)
        g = sc(x * 1.00, 0.16, 1.00, 0.014) + 0.012 * x * (1.0 - x)
        r = sc(x * 1.00, 0.16, 0.98, 0.012) + 0.024 * (x ** 1.50)
    elif profile == "slate_river_premonition":
        b = sc(x * 1.07, 0.20, 1.06, 0.024) + 0.056 * (1.0 - x * 0.25)
        g = sc(x * 0.97, 0.19, 1.06, 0.016) + 0.016 * (1.0 - x * 0.45)
        r = sc(x * 0.85, 0.19, 1.10, 0.010) + 0.012 * (x ** 2.15)
    elif profile == "ganga_indigo_night":
        b = sc(x * 1.09, 0.22, 1.10, 0.026) + 0.072 * (1.0 - x * 0.20)
        g = sc(x * 0.92, 0.21, 1.12, 0.014) + 0.018 * (1.0 - x * 0.40)
        r = sc(x * 0.76, 0.22, 1.18, 0.008) + 0.016 * (x ** 2.35)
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
        "vx": rng.uniform(8, 26), "vy": rng.uniform(-10, 14),
        "phase": rng.uniform(0, 2 * math.pi), "freq": rng.uniform(0.55, 1.65),
        "sway": rng.uniform(10, 26), "r": rng.uniform(1.8, 4.6),
        "b": rng.uniform(0.32, 0.88),
    } for _ in range(60)]
    fore = [{
        "x": rng.uniform(0, W), "y": rng.uniform(0, H),
        "vx": rng.uniform(20, 52), "vy": rng.uniform(-14, 16),
        "phase": rng.uniform(0, 2 * math.pi), "freq": rng.uniform(0.60, 1.45),
        "sway": rng.uniform(14, 38), "r": rng.uniform(5.0, 10.5),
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


class SamudraAnimator:
    """Artifact-free C1 smooth cv2.remap animation rig verified on S02E03-C grid sheets."""

    def __init__(self, landmarks: dict):
        v, u = np.mgrid[0:GRID_H, 0:GRID_W].astype(np.float32)
        self.u = u / (GRID_W - 1)
        self.v = v / (GRID_H - 1)
        self.base_x = (self.u * (OVR_W - 1)).astype(np.float32)
        self.base_y = (self.v * (OVR_H - 1)).astype(np.float32)
        self.wave_lr = self.u * 26.0 + self.v * 6.0
        self.wave_diag = self.u * 16.0 + self.v * 20.0
        self.wave_water = self.u * 28.0 + self.v * 52.0
        self.rigs = {k: self._build_rig(landmarks[k]) for k in ("C-SH01", "C-SH02", "C-SH03", "C-SH04")}

    def _m(self, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        return gmask(self.u, self.v, cx, cy, rx, ry)

    def _build_rig(self, lm: dict) -> dict:
        rig = {"chars": [], "foliage": [], "water": [], "props": []}
        for cname, pts in lm.get("characters", {}).items():
            entry = {"name": cname}
            if "head" in pts:
                hx, hy = pts["head"]
                entry["head"] = self._m(hx, hy, 0.068, 0.060)
            if "chest" in pts:
                cx, cy = pts["chest"]
                rx, ry = (0.115, 0.095) if cname not in ("devas_bank", "asuras_bank", "foreground_row") else (0.125, 0.105)
                entry["chest"] = self._m(cx, cy, rx, ry)
            if "hands" in pts:
                px, py = pts["hands"]
                entry["hands"] = self._m(px, py, 0.058, 0.048)
            if "cloth" in pts:
                px, py = pts["cloth"]
                entry["cloth"] = self._m(px, py, 0.120, 0.110)
            if "hair" in pts:
                px, py = pts["hair"]
                entry["hair"] = self._m(px, py, 0.072, 0.082)
            rig["chars"].append(entry)

        props = lm.get("props", {})
        if "cobra" in props:
            px, py = props["cobra"]
            rig["props"].append(("cobra", self._m(px, py, 0.048, 0.048)))
        if "vasuki_hood" in props:
            px, py = props["vasuki_hood"]
            rig["props"].append(("vasuki_hood", self._m(px, py, 0.105, 0.088)))
        if "vasuki_coil" in props:
            px, py = props["vasuki_coil"]
            rig["props"].append(("vasuki_coil", self._m(px, py, 0.25, 0.062)))
        if "kamadhenu" in props:
            px, py = props["kamadhenu"]
            rig["props"].append(("beast", self._m(px, py, 0.070, 0.058)))
        if "uchchaihshravas" in props:
            px, py = props["uchchaihshravas"]
            rig["props"].append(("beast", self._m(px, py, 0.070, 0.062)))
        if "airavata" in props:
            px, py = props["airavata"]
            rig["props"].append(("beast", self._m(px, py, 0.075, 0.082)))
        if "waterfall" in props:
            px, py = props["waterfall"]
            rig["props"].append(("waterfall", self._m(px, py, 0.045, 0.075)))

        for fz in props.get("foliage_zones", []):
            rig["foliage"].append(self._m(float(fz[0]), float(fz[1]), float(fz[2]), float(fz[2]) * 0.72))
        for wb in props.get("water_bands", []):
            rig["water"].append(self._m(float(wb[0]), float(wb[1]), float(wb[2]), float(wb[3])))
        return rig

    def animate(self, asset_key: str, mode: str, img_ovr: np.ndarray, t: float, u_scene: float) -> np.ndarray:
        rig = self.rigs[asset_key]
        dx = np.zeros((GRID_H, GRID_W), dtype=np.float32)
        dy = np.zeros((GRID_H, GRID_W), dtype=np.float32)

        is_ganga = mode in ("shiva_next_burden", "ganga_descent_teaser")
        is_tense = mode == "rival_banks_tension"

        for ci, c in enumerate(rig["chars"]):
            name = c["name"]
            ph = ci * 1.19
            if name == "shiva":
                amp = 0.85 if is_ganga else 1.0
                if "chest" in c:
                    dy += c["chest"] * (2.2 * amp * math.sin(t * 1.15))
                if "head" in c:
                    dx += c["head"] * (0.75 * amp * math.sin(t * 0.50))
                    dy += c["head"] * (0.85 * amp * math.sin(t * 1.05))
                if "hair" in c:
                    w = 3.2 if is_ganga else 2.0
                    dx += c["hair"] * (w * np.sin(self.wave_lr - t * (4.1 if is_ganga else 3.2)))
                if "cloth" in c:
                    dx += c["cloth"] * (1.8 * np.sin(self.wave_diag - t * 2.8))
            elif name == "parvati":
                if "chest" in c:
                    dy += c["chest"] * (1.9 * math.sin(t * 1.28 + ph))
                if "head" in c:
                    dy += c["head"] * (0.9 * math.sin(t * 1.10 + 0.4))
                    dx += c["head"] * (0.7 * math.sin(t * 0.62))
                if "hands" in c:
                    dy += c["hands"] * (1.1 * math.sin(t * 1.18))
                if "hair" in c:
                    dx += c["hair"] * (2.4 * np.sin(self.wave_lr - t * 3.4))
                if "cloth" in c:
                    dx += c["cloth"] * (2.2 * np.sin(self.wave_diag - t * 3.0))
                    dy += c["cloth"] * (1.1 * np.cos(self.wave_lr - t * 2.6))
            elif name == "foreground_row":
                if "chest" in c:
                    dy += c["chest"] * (1.2 * math.sin(t * 2.05))
                if "cloth" in c:
                    dx += c["cloth"] * (1.8 * np.sin(self.wave_diag - t * 3.6))
            elif name == "deva_fg":
                if "chest" in c:
                    dy += c["chest"] * (2.0 * math.sin(t * 1.22))
                if "head" in c:
                    dy += c["head"] * (0.8 * math.sin(t * 0.85))
                if "cloth" in c:
                    dx += c["cloth"] * (2.4 * np.sin(self.wave_diag - t * 3.2))
                if "hair" in c:
                    dx += c["hair"] * (1.8 * np.sin(self.wave_lr - t * 3.6))
            elif name == "dhanvantari":
                if "chest" in c:
                    dy += c["chest"] * (2.0 * math.sin(t * 1.25))
                if "head" in c:
                    dy += c["head"] * (0.85 * math.sin(t * 0.90))
                    dx += c["head"] * (0.7 * math.sin(t * 0.55))
                if "hair" in c:
                    dx += c["hair"] * (2.5 * np.sin(self.wave_lr - t * 3.7))
                if "cloth" in c:
                    dx += c["cloth"] * (3.2 * np.sin(self.wave_diag - t * 3.5))
                    dy += c["cloth"] * (1.6 * np.cos(self.wave_lr - t * 2.9))
            elif name in ("devas_bank", "asuras_bank"):
                bf = 1.95 if is_tense else 1.40
                ba = 1.6 if is_tense else 1.1
                if "chest" in c:
                    dy += c["chest"] * (ba * math.sin(t * bf + ph))

        # Props
        for pi, (pkind, pm) in enumerate(rig["props"]):
            if pkind == "cobra":
                dx += pm * (1.6 * math.sin(t * 1.45))
                dy += pm * (1.1 * math.cos(t * 1.15))
            elif pkind == "vasuki_hood":
                dx += pm * (3.0 * math.sin(t * 1.35))
                dy += pm * (2.0 * math.cos(t * 1.05))
            elif pkind == "vasuki_coil":
                # Subtle rhythmic horizontal pull during churning!
                dx += pm * (2.8 * math.sin(t * 2.10))
            elif pkind == "beast":
                dy += pm * (1.1 * math.sin(t * (1.15 + 0.18 * pi) + pi))
                dx += pm * (0.7 * math.cos(t * 0.8 + pi))
            elif pkind == "waterfall":
                dy += pm * (3.2 * np.sin(self.v * 70.0 - t * 6.5))

        # Foliage sway
        fol_amp = 3.2 if is_ganga else 2.6
        wf = np.sin(self.wave_lr * 0.88 - t * (3.4 if is_ganga else 2.7))
        for fm in rig["foliage"]:
            dx += fm * (fol_amp * wf)
            dy += fm * (fol_amp * 0.42 * np.cos(self.wave_diag * 0.78 - t * 2.2))

        # Luminous rolling water waves (artifact-free C1 sine ripple)
        w_amp = 3.6 if asset_key == "C-SH02" else 2.8
        for wm in rig["water"]:
            dx += wm * (w_amp * np.sin(self.wave_water * 0.65 - t * 3.1))
            dy += wm * (w_amp * 0.55 * np.cos(self.wave_lr * 1.15 - t * 2.6))

        mx = cv2.resize(self.base_x + dx, (OVR_W, OVR_H), interpolation=cv2.INTER_LINEAR)
        my = cv2.resize(self.base_y + dy, (OVR_W, OVR_H), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(img_ovr, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


# ---------------------------------------------------------------------------
# Camera Specs, VFX & Composition
# ---------------------------------------------------------------------------
def get_camera_spec(mode: str, u: float, t: float) -> dict:
    eu = ease_in_out(u)
    eout = ease_out(u)
    zoom, cx, cy, angle = 1.04 + 0.06 * eu, 0.50, 0.46, 0.0
    dx, dy = 1.0 * math.sin(t * 0.52), 0.75 * math.cos(t * 0.44)
    bloom_k = 0.22
    warm_bloom = True
    mist_tint = (165, 175, 195)
    mist_alpha = 0.10
    mist_band = (0.48, 0.28)
    mote_mode = "star_dust"
    mote_speed = 0.55
    mote_strength = 0.85
    shaft_cfg = None
    throat_glow = 0.0
    star_boost = 0.0
    crescent_glow = 0.0
    kaustubha_glow = 0.0
    lakshmi_glow = 0.0
    nectar_glow = 0.0
    sat_mult = 1.0
    exposure = 1.0
    dark_mist = 0.0

    if mode == "kailasa_hook_wide":
        zoom, cx, cy = 1.02 + 0.08 * eu, 0.50, 0.43 - 0.03 * eu
        bloom_k, warm_bloom = 0.24, False
        throat_glow = 0.55 + 0.14 * math.sin(t * 1.4)
        star_boost = 0.40 + 0.30 * eu
        crescent_glow = 0.24
        mist_tint, mist_alpha, mist_band = (170, 155, 145), 0.14 * (1.0 - 0.35 * eu), (0.38, 0.28)
        dark_mist = 0.20 * (1.0 - eu)
        mote_mode, mote_speed, mote_strength = "star_dust", 0.42, 0.90
    elif mode == "stars_brighten_sky":
        zoom, cx, cy = 1.10 - 0.07 * eu, 0.50 + 0.03 * eu, 0.40 - 0.08 * eu
        bloom_k, warm_bloom = 0.28, False
        throat_glow = 0.48 + 0.12 * math.sin(t * 1.5)
        star_boost = 0.72 + 0.35 * eu
        crescent_glow = 0.28
        mist_tint, mist_alpha, mist_band = (182, 198, 215), 0.10 * (1.0 - 0.4 * eu), (0.45, 0.28)
        mote_mode, mote_speed, mote_strength = "star_dust", 0.48, 1.15
    elif mode == "neelakantha_throat_cu":
        zoom, cx, cy = 1.22 + 0.10 * eu, 0.31, 0.35 - 0.01 * eu
        bloom_k, warm_bloom = 0.26, False
        throat_glow = 0.95 + 0.22 * math.sin(t * 1.8)
        star_boost = 0.50
        crescent_glow = 0.32
        mist_tint, mist_alpha = (162, 184, 212), 0.09
        mote_mode, mote_speed = "star_dust", 0.35
        dx *= 0.4; dy *= 0.4
    elif mode == "parvati_pride_tender":
        zoom, cx, cy = 1.20 + 0.09 * eu, 0.58 + 0.08 * eu, 0.37 - 0.01 * eu
        bloom_k, warm_bloom = 0.32, True
        throat_glow = 0.35
        shaft_cfg = ((0.90, 0.275), math.radians(155), 0.20, (140, 208, 252))
        mist_tint, mist_alpha = (145, 182, 224), 0.10
        mote_mode, mote_speed, mote_strength = "golden_dust", 0.45, 1.05
        dx *= 0.45; dy *= 0.45
    elif mode == "ocean_churn_resumes":
        zoom, cx, cy = 1.03 + 0.10 * eu, 0.50, 0.46 - 0.03 * eu
        bloom_k, warm_bloom = 0.30, True
        shaft_cfg = ((0.94, 0.16), math.radians(146), 0.24, (145, 212, 255))
        mist_tint, mist_alpha, mist_band = (192, 206, 220), 0.08, (0.36, 0.22)
        mote_mode, mote_speed, mote_strength = "golden_dust", 0.72, 1.00
    elif mode == "vasuki_mandara_push":
        zoom, cx, cy = 1.18 + 0.10 * eu, 0.55 + 0.04 * eu, 0.28 - 0.02 * eu
        bloom_k, warm_bloom = 0.32, True
        shaft_cfg = ((0.94, 0.16), math.radians(142), 0.26, (150, 216, 255))
        mist_tint, mist_alpha, mist_band = (188, 212, 232), 0.10, (0.34, 0.22)
        mote_mode, mote_speed, mote_strength = "golden_dust", 0.80, 1.10
    elif mode == "treasures_beasts_jewel":
        zoom, cx, cy = 1.24 + 0.06 * eu, 0.70 + 0.05 * eu, 0.31 + 0.02 * eu
        bloom_k, warm_bloom = 0.34, True
        kaustubha_glow = 0.92 + 0.26 * math.sin(t * 2.4)
        lakshmi_glow = 0.65 + 0.16 * math.sin(t * 1.9)
        shaft_cfg = ((0.56, 0.05), math.radians(78), 0.22, (155, 220, 255))
        mist_tint, mist_alpha, mist_band = (165, 206, 240), 0.09, (0.42, 0.26)
        mote_mode, mote_speed, mote_strength = "golden_dust", 0.52, 1.30
    elif mode == "lakshmi_parijata_wonder":
        zoom, cx, cy = 1.28 - 0.24 * eout, 0.58 - 0.08 * eout, 0.26 + 0.18 * eout
        bloom_k, warm_bloom = 0.38, True
        kaustubha_glow = 0.68 + 0.18 * math.sin(t * 2.2)
        lakshmi_glow = 1.05 + 0.25 * math.sin(t * 1.7)
        shaft_cfg = ((0.56, 0.05), math.radians(90), 0.28, (160, 222, 255))
        mist_tint, mist_alpha, mist_band = (172, 212, 246), 0.11, (0.36, 0.24)
        mote_mode, mote_speed, mote_strength = "golden_dust", 0.48, 1.40
    elif mode == "dhanvantari_arrival":
        zoom, cx, cy = 1.04 + 0.14 * eu, 0.50 + 0.02 * eu, 0.44 - 0.07 * eu
        bloom_k, warm_bloom = 0.36, True
        nectar_glow = 0.95 + 0.26 * math.sin(t * 2.2)
        shaft_cfg = ((0.65, 0.08), math.radians(102), 0.24, (145, 212, 255))
        mist_tint, mist_alpha, mist_band = (162, 198, 232), 0.10, (0.56, 0.24)
        mote_mode, mote_speed, mote_strength = "golden_dust", 0.60, 1.22
    elif mode == "rival_banks_tension":
        zoom, cx, cy = 1.24 + 0.06 * eu, 0.45 + 0.10 * eu, 0.33
        angle = -0.35 + 0.70 * eu
        bloom_k, warm_bloom, sat_mult = 0.24, True, 0.94 - 0.06 * eu
        nectar_glow = 0.85 + 0.28 * math.sin(t * 3.1)
        mist_tint, mist_alpha = (128, 146, 174), 0.12
        mote_mode, mote_speed, mote_strength = "golden_dust", 0.38, 0.90
        dx *= 0.38; dy *= 0.38
    elif mode == "manthana_arc_reflect":
        zoom, cx, cy = 1.18 - 0.16 * eu, 0.50, 0.44 + 0.01 * eu
        bloom_k, warm_bloom = 0.28, True
        shaft_cfg = ((0.94, 0.16), math.radians(146), 0.20, (145, 208, 250))
        mist_tint, mist_alpha, mist_band = (182, 198, 220), 0.10, (0.40, 0.24)
        mote_mode, mote_speed, mote_strength = "golden_dust", 0.46, 0.95
    elif mode == "shiva_next_burden":
        zoom, cx, cy = 1.24 + 0.10 * eu, 0.31, 0.32 - 0.01 * eu
        bloom_k, warm_bloom, sat_mult = 0.24, False, 0.88 - 0.10 * eu
        throat_glow = 0.78 + 0.18 * math.sin(t * 1.6)
        crescent_glow = 0.36
        star_boost = 0.55
        mist_tint, mist_alpha, mist_band = (210, 178, 142), 0.18 * (0.6 + 0.5 * eu), (0.36, 0.28)
        mote_mode, mote_speed, mote_strength = "river_mist", 0.85, 1.15
        dx *= 0.30; dy *= 0.30
    elif mode == "ganga_descent_teaser":
        zoom, cx, cy = 1.20 - 0.17 * eu, 0.46 + 0.04 * eu, 0.34 - 0.07 * eu
        bloom_k, warm_bloom, sat_mult, exposure = 0.26, False, 0.78 - 0.12 * eu, 0.94 - 0.08 * eu
        throat_glow = 0.62 * (1.0 - 0.3 * eu)
        crescent_glow = 0.42
        star_boost = 0.82 + 0.25 * math.sin(t * 1.3)
        dark_mist = 0.28 * eu
        mist_tint, mist_alpha, mist_band = (228, 194, 152), 0.24, (0.30, 0.30)
        mote_mode, mote_speed, mote_strength = "river_mist", 1.15, 1.35
        dx *= 0.25; dy *= 0.25
    else:
        raise ValueError(f"Unknown camera mode: {mode}")

    zoom = max(1.02, min(1.38, zoom))
    return {
        "zoom": zoom, "cx": cx, "cy": cy, "angle": angle, "dx": dx, "dy": dy,
        "bloom_k": bloom_k, "warm_bloom": warm_bloom,
        "mist_tint": mist_tint, "mist_alpha": mist_alpha, "mist_band": mist_band,
        "mote_mode": mote_mode, "mote_speed": mote_speed, "mote_strength": mote_strength,
        "shaft_cfg": shaft_cfg, "throat_glow": throat_glow, "star_boost": star_boost,
        "crescent_glow": crescent_glow, "kaustubha_glow": kaustubha_glow,
        "lakshmi_glow": lakshmi_glow, "nectar_glow": nectar_glow,
        "sat_mult": sat_mult, "exposure": exposure, "dark_mist": dark_mist,
    }


def warp_camera(img: np.ndarray, zoom: float, cx: float, cy: float,
                angle_deg: float = 0.0, dx_px: float = 0.0, dy_px: float = 0.0) -> np.ndarray:
    sh, sw = img.shape[:2]
    eff = (W / sw) * zoom
    hw, hh = (W * 0.5) / eff, (H * 0.5) / eff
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
        mask = np.clip((lum - 150.0) / 80.0, 0.0, 1.0) * np.clip((r - b - 10.0) / 55.0, 0.0, 1.0)
    else:
        mask = np.clip((lum - 160.0) / 76.0, 0.0, 1.0)
    src = small_f * mask[:, :, None]
    return (cv2.GaussianBlur(src, (0, 0), 7.0) * 0.65 + cv2.GaussianBlur(src, (0, 0), 19.0) * 0.80) * intensity


def apply_bloom(frame_bgr: np.ndarray, intensity: float, warm_only: bool = True) -> np.ndarray:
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
    beam = rays * falloff * np.exp(-((fan / 0.56) ** 2)) * strength
    return beam[:, :, None] * np.array(color_bgr, dtype=np.float32)[None, None, :]


def blend_lut(frame: np.ndarray, lut_a: np.ndarray, lut_b: np.ndarray, w: float) -> np.ndarray:
    if w <= 0.01:
        return cv2.LUT(frame, lut_a)
    if w >= 0.99:
        return cv2.LUT(frame, lut_b)
    return cv2.addWeighted(cv2.LUT(frame, lut_a), 1.0 - w, cv2.LUT(frame, lut_b), w, 0.0)


def _add_halo(add_s: np.ndarray, lm_pt: dict | None, gain: float, col_bgr: tuple[float, float, float],
              zoom: float, cx: float, cy: float, angle: float, dx: float, dy: float, strength: float = 0.28):
    if not lm_pt or gain <= 0.02:
        return
    ax, ay = map_norm_to_screen(lm_pt["u"], lm_pt["v"], zoom, cx, cy, angle, dx, dy)
    rx_s = lm_pt["rx"] * zoom * LIGHT_W
    ry_s = lm_pt["ry"] * zoom * LIGHT_H
    dist2 = ((XX_S - ax * 0.25) / max(rx_s, 6.0)) ** 2 + ((YY_S - ay * 0.25) / max(ry_s, 6.0)) ** 2
    halo = np.exp(-dist2 * 1.65) * strength * gain
    add_s += halo[:, :, None] * np.array(col_bgr, dtype=np.float32)[None, None, :]


def render_scene_frame(scene: dict, img_ovr: np.ndarray, lm: dict, u: float, t: float,
                       animator: SamudraAnimator, luts: dict, mist_tile: np.ndarray,
                       mid_pts: list, fore_pts: list, vig_u8: np.ndarray,
                       grain_bank: list, frame_idx: int) -> np.ndarray:
    asset_key = scene["asset"]
    mode = scene["mode"]
    cam = get_camera_spec(mode, u, t)
    zoom, cx, cy, angle, dx, dy = cam["zoom"], cam["cx"], cam["cy"], cam["angle"], cam["dx"], cam["dy"]

    anim_ovr = animator.animate(asset_key, mode, img_ovr, t, u)
    frame = warp_camera(anim_ovr, zoom, cx, cy, angle_deg=angle, dx_px=dx, dy_px=dy)
    if zoom >= 1.24:
        blurred = cv2.GaussianBlur(frame, (0, 0), 1.0)
        frame = cv2.addWeighted(frame, 1.20, blurred, -0.20, 0)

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

    # Localized Neelakantha blue-throat shimmer (C-SH01)
    _add_halo(add_s, lm.get("blue_throat"), cam["throat_glow"], (255.0, 148.0, 72.0),
              zoom, cx, cy, angle, dx, dy, strength=0.22)

    # Crescent moon glint (C-SH01)
    cr = lm.get("crescent")
    if cr and cam["crescent_glow"] > 0.04:
        gx, gy = map_norm_to_screen(cr["u"], cr["v"], zoom, cx, cy, angle, dx, dy)
        if 8 < gx < W - 8 and 8 < gy < H - 8:
            gl = np.exp(-(((XX_S - gx * 0.25) ** 2 + (YY_S - gy * 0.25) ** 2) / (5.5 ** 2)))
            shim = cam["crescent_glow"] * (0.65 + 0.35 * math.sin(t * 2.1))
            add_s += (gl * shim)[:, :, None] * np.array([255.0, 232.0, 200.0], dtype=np.float32)[None, None, :]

    # Twinkling clear Kailasa stars (C-SH01)
    if cam["star_boost"] > 0.05 and lm.get("stars"):
        for si, (su, sv) in enumerate(lm["stars"]):
            sx, sy = map_norm_to_screen(su, sv, zoom, cx, cy, angle, dx, dy)
            if 4 < sx < W - 4 and 4 < sy < H - 4:
                twk = (0.45 + 0.55 * math.sin(t * (1.8 + 0.37 * (si % 5)) + si * 1.3)) ** 2
                gl = np.exp(-(((XX_S - sx * 0.25) ** 2 + (YY_S - sy * 0.25) ** 2) / (1.8 ** 2)))
                add_s += (gl * twk * 0.55 * cam["star_boost"])[:, :, None] * np.array([255.0, 240.0, 218.0], dtype=np.float32)[None, None, :]

    # Kaustubha jewel rainbow-gold aura & Lakshmi lotus radiance (C-SH03)
    _add_halo(add_s, lm.get("kaustubha"), cam["kaustubha_glow"], (165.0, 224.0, 255.0),
              zoom, cx, cy, angle, dx, dy, strength=0.34)
    _add_halo(add_s, lm.get("lakshmi_aura"), cam["lakshmi_glow"], (128.0, 214.0, 255.0),
              zoom, cx, cy, angle, dx, dy, strength=0.32)

    # Golden nectar pot radiance (C-SH04)
    _add_halo(add_s, lm.get("nectar_pot"), cam["nectar_glow"], (92.0, 206.0, 255.0),
              zoom, cx, cy, angle, dx, dy, strength=0.32)

    # Volumetric sun shafts
    if cam["shaft_cfg"] is not None:
        sc = cam["shaft_cfg"]
        beams = compute_sun_shafts_small(sc[0], sc[1], sc[2], sc[3], t)
        if beams is not None:
            add_s += beams * (1.0 - small_f * (0.12 / 255.0))

    # Drifting atmospheric mist (gentle morning clarity or cool rushing Ganga-teaser mist)
    th, tw = mist_tile.shape
    is_river = cam["mote_mode"] == "river_mist"
    m_spd = 18.0 if not is_river else 36.0
    m_vspd = -3.0 if not is_river else 22.0
    scrolled = np.roll(np.roll(mist_tile, -int(t * m_spd) % tw, axis=1), -int(t * m_vspd) % th, axis=0)
    sm_s = cv2.resize(scrolled, (LIGHT_W, LIGHT_H), interpolation=cv2.INTER_LINEAR)
    bc, bw = cam["mist_band"]
    sm_s *= np.exp(-((YY_NORM_S - bc) / bw) ** 2) * 1.35 * cam["mist_alpha"]
    add_s += sm_s[:, :, None] * np.array(cam["mist_tint"], dtype=np.float32)[None, None, :] * (1.0 - small_f / 255.0)

    if cam["dark_mist"] > 0.01:
        fog_s = np.clip((YY_NORM_S - 0.12) * 1.2, 0.0, 1.0)
        veil = np.clip(0.30 * cam["dark_mist"] * (1.0 - 0.40 * fog_s) * sm_s * 3.0, 0.0, 0.48)
        dark_u8 = cv2.resize(np.clip((1.0 - veil) * 255.0, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
        frame = cv2.multiply(frame, cv2.merge([dark_u8, dark_u8, dark_u8]), scale=1.0 / 255.0)

    # Parallax motes (star dust, golden cosmic motes, or rushing cool Ganga spray)
    m_mode, m_spd_p, m_str = cam["mote_mode"], cam["mote_speed"], cam["mote_strength"]
    p_canvas = np.zeros((LIGHT_H, LIGHT_W, 3), dtype=np.uint8)
    for bank, rad_scale, base_p in ((mid_pts, 0.34, 0.48), (fore_pts, 0.36, 0.32)):
        for pt in bank:
            if m_mode == "river_mist":
                px = (pt["x"] + t * pt["vx"] * 0.55 * m_spd_p + pt["sway"] * math.sin(t * pt["freq"] + pt["phase"])) % W
                py = (pt["y"] + t * (abs(pt["vy"]) * 2.1 + 36.0) * m_spd_p) % H
            else:
                px = (pt["x"] + t * pt["vx"] * m_spd_p + pt["sway"] * math.sin(t * pt["freq"] * max(0.2, m_spd_p) + pt["phase"])) % W
                py = (pt["y"] + t * pt["vy"] * m_spd_p) % H
            pulse = (base_p + 0.45 * (0.5 + 0.5 * math.sin(t * 2.1 + pt["phase"]))) * pt["b"] * m_str
            if m_mode == "golden_dust":
                col = (int(min(255, 118 * pulse)), int(min(255, 208 * pulse)), int(min(255, 254 * pulse)))
            elif m_mode == "star_dust":
                col = (int(min(255, 240 * pulse)), int(min(255, 224 * pulse)), int(min(255, 202 * pulse)))
            else:
                col = (int(min(255, 236 * pulse)), int(min(255, 198 * pulse)), int(min(255, 152 * pulse)))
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


def make_render_ctx(timeline: dict, landmarks: dict):
    asset_keys = sorted({s["asset"] for s in timeline["scenes"]})
    imgs = {k: load_overscan_bgr(k) for k in asset_keys}
    animator = SamudraAnimator(landmarks)
    lut_names = sorted({s["lut_a"] for s in timeline["scenes"]} | {s["lut_b"] for s in timeline["scenes"]})
    luts = {k: build_color_lut(k) for k in lut_names}
    rng = np.random.default_rng(20303)
    mist_tile = make_mist_tile(rng)
    mid_pts, fore_pts = make_mote_bank(rng)
    vig_u8 = make_vignette_scrim_u8()
    grain_bank = []
    for _ in range(6):
        g = rng.normal(0.0, 1.9, (H, W))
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
        elif mode == "exhale_dissolve":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            frame = cv2.convertScaleAbs(blend, alpha=1.0 - 0.14 * bell, beta=0.0)
        elif mode == "sharp_cut":
            frame = cv2.convertScaleAbs(frame, alpha=1.0 - 0.18 * bell, beta=0.0)
        elif mode == "mist_dissolve":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            a_m = 0.24 * bell
            mist = np.full_like(blend, (152, 134, 118))
            frame = cv2.addWeighted(blend, 1.0 - a_m, mist, a_m, 0.0)
        elif mode == "light_dissolve":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            a_g = 0.28 * bell
            glow = np.full_like(blend, (156, 210, 248))
            frame = cv2.addWeighted(blend, 1.0 - a_g, glow, a_g, 0.0)
        elif mode == "shadow_dip":
            blend = cv2.addWeighted(get_scene(i - 1), 1.0 - w, get_scene(i), w, 0.0)
            frame = cv2.convertScaleAbs(blend, alpha=1.0 - 0.58 * bell, beta=0.0)
        elif mode == "fade_through_black":
            if t < bt:
                frame = cv2.convertScaleAbs(get_scene(i - 1), alpha=ease_in_out((bt - t) / hw), beta=0.0)
            else:
                frame = cv2.convertScaleAbs(get_scene(i), alpha=ease_in_out((t - bt) / hw), beta=0.0)
        else:
            raise ValueError(f"Unknown transition_in mode: {mode}")

    if t < 0.55:
        frame = cv2.convertScaleAbs(frame, alpha=ease_out(t / 0.55), beta=0.0)
    elif t > D - 1.80:
        frame = cv2.convertScaleAbs(frame, alpha=ease_in_out(max(0.0, (D - t) / 1.80)), beta=0.0)
    return frame


def render_picture(timeline: dict, landmarks: dict) -> Path:
    scenes = timeline["scenes"]
    D = float(timeline["duration"])
    total_frames = int(timeline["total_frames"])
    out_pic = P_DIR / "exports/S02E03-C-picture-master.mp4"
    out_pic.parent.mkdir(parents=True, exist_ok=True)
    ctx = make_render_ctx(timeline, landmarks)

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
            print(f"[S02E03-C] Rendered {f_idx + 1}/{total_frames} frames ({(f_idx + 1) / FPS:.1f}s)", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg picture render failed:\n{err}")
    del ctx
    gc.collect()
    return out_pic


# ---------------------------------------------------------------------------
# Graded Hero Cover Thumbnail (C-SH04: Dhanvantari & Golden Nectar Pot)
# ---------------------------------------------------------------------------
def make_cover(timeline: dict) -> Path:
    src = (P_DIR / timeline["cover_base_image"]).resolve()
    im = ImageOps.fit(Image.open(src), (W, H), method=Image.Resampling.LANCZOS)
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    bgr = apply_bloom(bgr, 0.30, warm_only=True)
    bgr = cv2.LUT(bgr, build_color_lut("golden_amber_rivalry"))

    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(H):
        if y < 320:
            d.line((0, y, W, y), fill=(8, 12, 16, int(222 * (1.0 - y / 320.0) ** 1.22)))
        if y >= 1180:
            d.line((0, y, W, y), fill=(8, 12, 16, int(235 * (y - 1180) / (H - 1180))))

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    f_br = ImageFont.truetype(BOLD_PATH, 38)
    f_cd = ImageFont.truetype(LATIN_PATH, 24)
    sd.text((76, 70), "കഥാനേരം", font=f_br, fill=(0, 0, 0, 215))
    sd.text((W - 84, 85), timeline["code_label"], font=f_cd, anchor="ra", fill=(0, 0, 0, 230))

    title_txt = timeline["cover_title"]
    t_size = 88
    while t_size > 54 and ImageFont.truetype(BOLD_PATH, t_size).getlength(title_txt) > 920:
        t_size -= 4
    f_ti = ImageFont.truetype(BOLD_PATH, t_size)
    sd.text((80, 1411), title_txt, font=f_ti, fill=(0, 0, 0, 210))

    sub_txt = timeline["cover_subtitle"]
    s_size = 36
    while s_size > 24 and ImageFont.truetype(FONT_PATH, s_size).getlength(sub_txt) > 920:
        s_size -= 2
    f_sb = ImageFont.truetype(FONT_PATH, s_size)
    sd.text((80, 1548), sub_txt, font=f_sb, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=4.2))
    ov = Image.alpha_composite(ov, sh)

    d = ImageDraw.Draw(ov)
    d.text((76, 68), "കഥാനേരം", font=f_br, fill="#EEE5D6")
    d.text((W - 84, 83), timeline["code_label"], font=f_cd, anchor="ra", fill="#E8CE96")
    d.line((76, 142, W - 84, 142), fill=(184, 148, 80, 180), width=2)
    d.text((80, 1408), title_txt, font=f_ti, fill="#F6F0E4")
    d.text((80, 1546), sub_txt, font=f_sb, fill="#E6D6B7")

    ml_meta = ImageFont.truetype(FONT_PATH, 30)
    lat_meta = ImageFont.truetype(LATIN_PATH, 28)
    nx = draw_mixed_text(d, (80, 1656), timeline["cover_meta_ml"], ml_meta, lat_meta, "#D4BB87", y_lat_offset=4)
    d.text((nx, 1660), timeline["cover_meta_lat"], font=lat_meta, fill="#D4BB87")

    out = P_DIR / "exports/S02E03-C-cover.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(im, ov).convert("RGB").save(out, quality=94)
    return out


# ---------------------------------------------------------------------------
# Stage 5: Waveform Proofs, QA Frames, Contact Sheet & Full Validation
# ---------------------------------------------------------------------------
def make_waveform_proofs(nar_48k: Path, mix_wav: Path, placed_log: list) -> list:
    proof_dir = P_DIR / "review/sfx-proof"
    proof_dir.mkdir(parents=True, exist_ok=True)
    voice = decode_audio_ffmpeg(nar_48k, channels=1, sr=SR)
    mix = decode_audio_ffmpeg(mix_wav, channels=1, sr=SR)
    cw, ch = 960, 260
    fnt = ImageFont.truetype(LATIN_PATH, 16)
    summary = []
    for k, cue in enumerate(placed_log, 1):
        ts = float(cue["anchor_sec"])
        label = f"{k:02d}_{cue['id']}"
        w0 = max(0, int((ts - 1.4) * SR))
        w1 = min(len(mix), int((ts + 2.0) * SR))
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


def export_qa_and_validate(timeline: dict, audio_info: dict, cap_stats: dict) -> dict:
    cap_mp4 = P_DIR / "exports/S02E03-C-captioned.mp4"
    clean_mp4 = P_DIR / "exports/S02E03-C-clean.mp4"
    pic_mp4 = P_DIR / "exports/S02E03-C-picture-master.mp4"
    cover_jpg = P_DIR / "exports/S02E03-C-cover.jpg"
    srt_p = P_DIR / "exports/S02E03-C-malayalam.srt"
    vtt_p = P_DIR / "exports/S02E03-C-malayalam.vtt"
    voice_orig = P_DIR / timeline["audio"]

    for mp4 in (pic_mp4, clean_mp4, cap_mp4):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "null", "-"],
                           capture_output=True, text=True)
        if r.returncode != 0 or r.stderr.strip():
            raise RuntimeError(f"Decode error in {mp4.name}: {r.stderr}")

    review_dir = P_DIR / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    scenes = timeline["scenes"]
    tiles = []
    for idx, s in enumerate(scenes, 1):
        ts = (s["start"] + s["end"]) * 0.5
        out = review_dir / f"qa-{idx:02d}_{s['id']}.png"
        run_ffmpeg(["-ss", f"{ts:.2f}", "-i", cap_mp4, "-frames:v", "1", out])
        tile = cv2.resize(cv2.imread(str(out)), (300, 533), interpolation=cv2.INTER_AREA)
        cv2.putText(tile, f"{s['id']} {s['mode']}", (8, 520),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (235, 224, 198), 2, cv2.LINE_AA)
        tiles.append(tile)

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
    proof_summary = make_waveform_proofs(audio_info["nar_48k"], audio_info["mix_wav"], audio_info["placed_sfx"])

    to_hash = [cap_mp4, clean_mp4, pic_mp4, srt_p, vtt_p, cover_jpg,
               P_DIR / "assets/branding-overlay.png", audio_info["music_bed"], voice_orig]
    sums = [f"{sha256_file(x)}  {x.relative_to(P_DIR)}" for x in to_hash]
    (review_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    report = {
        "episode": "S02E03",
        "part": "C",
        "code_label": timeline["code_label"],
        "footer_title": timeline["footer_title"],
        "recording_source": str(voice_orig.relative_to(P_DIR)),
        "recording_sha256": sha256_file(voice_orig),
        "recording_true_duration_sec": round(audio_info["true_dur"], 3),
        "tail_pad_sec": timeline["tail_pad_sec"],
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
        "loudness_calibration_gain_db": audio_info["gain_adj_db"],
        "loudness_stereo_mp4": stereo_m,
        "loudness_mono_fold_mp4": mono_m,
        "zero_synthetic_noise_bed": True,
        "approved_mixkit_sources": [21, 127, 587, 614],
        "music_stem_qa": audio_info["anti_noise_qa"],
        "music_processing": {
            "eq_filter": audio_info["music_info"]["eq_filter"],
            "normalization_gain_db": audio_info["music_info"]["normalization_gain_db"],
            "pre_duck_ebur128": audio_info["music_info"]["pre_duck_ebur128"],
        },
        "captions": cap_stats,
        "sfx_cue_count": len(audio_info["placed_sfx"]),
        "waveform_proofs": proof_summary,
        "branding": f"Ep 3/4/5 signature കഥാനേരം header/footer ({timeline['code_label']}, {timeline['footer_title']})",
        "full_decode_errors": 0,
        "placed_sfx": audio_info["placed_sfx"],
        "caveats": [
            "Original WAV header had byterate=96000 quirk for 24 kHz mono 16-bit PCM; bypassed cleanly via wave.readframes() and polyphase upsampled to 48 kHz.",
            "Caption boundaries are aligned to measured acoustic breath pauses; recommend a listening review before publishing.",
            "Automated spectral flatness and separation metrics confirm harmonic music and speech clarity, not subjective musical taste; audition the exported MP4 before upload.",
            "Generated artwork remains generated artwork after animation, grading, and editing.",
        ],
    }
    (review_dir / "validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke-test", action="store_true")
    ap.add_argument("--audio-only", action="store_true")
    args = ap.parse_args()

    timeline, landmarks, music_plan, sfx_plan = load_configs()
    D = float(timeline["duration"])

    if args.smoke_test:
        print("=== Smoke testing S02E03 Part C ===", flush=True)
        bp = build_branding_overlay(timeline)
        srt_p, vtt_p, ass_p, cap_stats = build_captions()
        cov_p = make_cover(timeline)
        ctx = make_render_ctx(timeline, landmarks)
        scenes = timeline["scenes"]
        pts = sorted({0, int(timeline["total_frames"]) - 1, *[int((s["start_frame"] + s["end_frame"]) // 2) for s in scenes]})
        for fi in pts:
            fr = compose_frame(fi, scenes, D, ctx)
            assert fr.shape == (H, W, 3) and fr.dtype == np.uint8
        print(f"SMOKE TEST OK: {len(pts)} frames | {cap_stats} | {bp.name} | {cov_p.name}", flush=True)
        return

    print("=== Stage 1: Branding, verbatim Malayalam captions & cover ===", flush=True)
    brand_png = build_branding_overlay(timeline)
    srt_p, vtt_p, ass_p, cap_stats = build_captions()
    cover_jpg = make_cover(timeline)
    print(f"Captions: {json.dumps(cap_stats, ensure_ascii=False)}", flush=True)

    print("=== Stage 2: Epic Mixkit music bed (-35 LUFS) + sparse CC0 SFX + -16 LUFS mix ===", flush=True)
    audio_info = build_audio(timeline, music_plan, sfx_plan)
    print(f"Mix stereo={audio_info['mix_stereo_ebur128']} | mono={audio_info['mix_mono_ebur128']}", flush=True)
    if args.audio_only:
        make_waveform_proofs(audio_info["nar_48k"], audio_info["mix_wav"], audio_info["placed_sfx"])
        return

    print(f"=== Stage 3: Streaming {timeline['total_frames']} frames into ffmpeg (threads=2) ===", flush=True)
    pic_mp4 = render_picture(timeline, landmarks)

    print("=== Stage 4: Muxing clean & captioned MP4s ===", flush=True)
    brand_fc = (
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.55:alpha=1,"
        f"fade=t=out:st={D - 1.80:.3f}:d=1.80:alpha=1[br];"
        f"[0:v][br]overlay=0:0:format=auto"
    )
    for captioned in (False, True):
        out_name = "S02E03-C-captioned.mp4" if captioned else "S02E03-C-clean.mp4"
        vf_tail = f",ass={ass_p.relative_to(P_DIR)}[v]" if captioned else "[v]"
        run_ffmpeg([
            "-i", pic_mp4,
            "-loop", "1", "-framerate", str(FPS), "-t", f"{D:.6f}", "-i", brand_png,
            "-i", audio_info["mix_wav"],
            "-filter_complex", brand_fc + vf_tail,
            "-map", "[v]", "-map", "2:a:0",
            "-t", f"{D:.6f}",
            "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            "-movflags", "+faststart",
            P_DIR / "exports" / out_name,
        ])
        print(f"Muxed {out_name}", flush=True)

    print("=== Stage 5: Full decode check, QA frames, proofs & validation ===", flush=True)
    report = export_qa_and_validate(timeline, audio_info, cap_stats)
    print(json.dumps({k: v for k, v in report.items() if k != "placed_sfx"}, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
