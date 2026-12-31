#!/usr/bin/env python3
"""S01E05 v2 Cinematic Build — ദ്രോണാചാര്യർ (2_47PM WAV).

Builds inside seasons/season-01/episodes/episode-05/ep5-v2/ without touching
production/ exports or the supplied original recording.

Features:
- Signature Ep 3/4 കഥാനേരം branding overlay (S01 / E05, ദ്രോണാചാര്യർ)
- Localized character & cloth animation via smooth C1 cv2.remap warp fields
- Story-motivated visual transitions (dust-sweep, wind whip, shadow dip,
  sharp emotional cut, mist dissolve, dignified fade-through-black)
- Volumetric sunlight shafts, multi-octave rolling dust/mist, 3-layer parallax
  particles, tear glint & sword glint, flickering distant camp lamp in SH06
- Progressive story-arc color grading LUTs + soft vignette + organic grain
- Real CC0 SFX (18 cues) + S01E03 Kurukshetra wind/cloth bed (bow snap excluded),
  sidechain-ducked beneath the untouched 2_47PM narration, stereo -16.0 LUFS
- Animated Malayalam ASS captions + SRT + VTT (verified verbatim vs AUDIO_TAGGED.txt)
- Graded portrait cover JPG + waveform proofs + QA frames + validation report
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
import wave
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import ndimage, signal

P = Path(__file__).resolve().parents[1]          # .../episode-05/ep5-v2
EP = P.parent                                    # .../episode-05
PROJECT = EP.parents[3]                          # .../HINDU MYTHOLOGY
VOICE = P / "audio/recordings/S01E05-narration-2_47PM-original.wav"
TAGGED_SCRIPT = EP / "AUDIO_TAGGED.txt"
WIND_SRC = PROJECT / "demos/S01E03/audio/effects/music-61.8s-89e5a9534e38.wav"
SFX_ROOT = Path.home() / ".gemini/config/skills/sound-effects/sfx"
SFX_MANIFEST = SFX_ROOT / "manifest.json"

FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf"
LATIN_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W, H, FPS, SR = 1080, 1920, 24, 48000
OVR_W, OVR_H = 1296, 2304     # 1.20x overscan for pan/zoom/tilt/shake without borders
GRID_W, GRID_H = 216, 384     # 1/6 res smooth warp grid (mathematically smooth, super fast)
CAPTION_FONT_SIZE = 48
CAPTION_MAX_WIDTH = 840


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def run(args, cwd=P):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
        cwd=cwd, capture_output=True, text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{r.stderr}")


def clock(t: float, mode: str = "srt") -> str:
    if mode == "ass":
        n = round(t * 100)
        return f"{n // 360000}:{n // 6000 % 60:02}:{n // 100 % 60:02}.{n % 100:02}"
    n = round(t * 1000)
    sep = "." if mode == "vtt" else ","
    return f"{n // 3600000:02}:{n // 60000 % 60:02}:{n // 1000 % 60:02}{sep}{n % 1000:03}"


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def ease_in(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u


def ease_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) * (1.0 - u)


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def decode_audio(path: Path, channels: int = 2, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path),
         "-ac", str(channels), "-ar", str(sr), "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    arr = np.frombuffer(raw, dtype=np.float32).copy()
    return arr.reshape(-1, channels) if channels > 1 else arr


def write_wav_f32(path: Path, audio: np.ndarray, sr: int = SR):
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(audio)))
    if peak > 0.99:
        audio = audio * (0.98 / peak)
    pcm = np.clip(audio * 32767.0, -32768, 32767).astype(np.int16)
    ch = 1 if pcm.ndim == 1 else pcm.shape[1]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def butter_lowpass(x: np.ndarray, cutoff_hz: float, sr: int = SR) -> np.ndarray:
    if cutoff_hz <= 0 or cutoff_hz >= sr * 0.48:
        return x
    sos = signal.butter(2, cutoff_hz, btype="lowpass", fs=sr, output="sos")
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


# ---------------------------------------------------------------------------
# Stage 1: Signature Ep 3/4 Branding Overlay + Subtitles + Cover
# ---------------------------------------------------------------------------
def build_branding_overlay() -> Path:
    """Exact signature കഥാനേരം header/footer matching S01E03 & S01E04."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Top scrim slightly richer than night-only E04 so daytime skies keep crisp legibility;
    # bottom scrim frames Malayalam captions + gold episode title cleanly.
    for y in range(H):
        alpha = int(195 * max(0.0, (y - 1220) / (H - 1220)) ** 1.15)
        if y < 270:
            alpha = max(alpha, int(165 * (1.0 - y / 270.0) ** 1.35))
        if alpha > 0:
            d.line((0, y, W, y), fill=(13, 20, 20, alpha))

    # Soft shadow layer behind top/bottom typography for bright sunlit frames.
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    f_brand = ImageFont.truetype(BOLD_PATH, 36)
    f_code = ImageFont.truetype(LATIN_PATH, 22)
    f_title = ImageFont.truetype(FONT_PATH, 27)
    sd.text((70, 67), "കഥാനേരം", font=f_brand, fill=(0, 0, 0, 170))
    sd.text((W - 90, 82), "S01 / E05", font=f_code, anchor="ra", fill=(0, 0, 0, 170))
    sd.text((W // 2, 1782), "ദ്രോണാചാര്യർ", font=f_title, anchor="mm", fill=(0, 0, 0, 165))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3.5))
    im = Image.alpha_composite(im, sh)

    d = ImageDraw.Draw(im)
    d.text((70, 65), "കഥാനേരം", font=f_brand, fill="#EEE5D6")
    d.text((W - 90, 80), "S01 / E05", font=f_code, anchor="ra", fill="#D1B37C")
    d.line((72, 142, W - 90, 142), fill=(184, 148, 80, 170), width=2)
    d.text((W // 2, 1780), "ദ്രോണാചാര്യർ", font=f_title, anchor="mm", fill="#CDB88D")

    out = P / "assets/branding-overlay.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def balanced_wrap(text: str, font: ImageFont.FreeTypeFont, max_w: int = CAPTION_MAX_WIDTH):
    if font.getlength(text) <= max_w:
        return [text]
    words = text.split()
    if len(words) < 2:
        return [text]
    best, best_score = None, float("inf")
    for k in range(1, len(words)):
        l1, l2 = " ".join(words[:k]), " ".join(words[k:])
        w1, w2 = font.getlength(l1), font.getlength(l2)
        if w1 <= max_w and w2 <= max_w:
            sc = abs(w1 - w2) + (200 if len(words[k:]) == 1 else 0)
            if sc < best_score:
                best_score, best = sc, [l1, l2]
    if best:
        return best
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if cur and font.getlength(cand) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


def build_captions() -> tuple[Path, Path, Path]:
    cues = json.loads((P / "source/phrase-timing.json").read_text(encoding="utf-8"))

    # Verify verbatim match against AUDIO_TAGGED.txt (stripping <tags>).
    tagged_raw = TAGGED_SCRIPT.read_text(encoding="utf-8")
    expected_norm = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tagged_raw)).strip()
    actual_norm = re.sub(r"\s+", " ", " ".join(c["text"] for c in cues)).strip()
    if expected_norm != actual_norm:
        raise ValueError(
            f"Caption text mismatch vs AUDIO_TAGGED.txt!\nExpected: {expected_norm}\nActual:   {actual_norm}"
        )

    (P / "source/captions.json").write_text(
        json.dumps(cues, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    srt_blocks = [
        f"{i}\n{clock(c['start'], 'srt')} --> {clock(c['end'], 'srt')}\n{c['text']}\n"
        for i, c in enumerate(cues, 1)
    ]
    srt_text = "\n".join(srt_blocks)
    srt_path = P / "exports/S01E05-v2-captions-ml.srt"
    vtt_path = P / "exports/S01E05-v2-captions-ml.vtt"
    srt_path.write_text(srt_text, encoding="utf-8")
    vtt_path.write_text(
        "WEBVTT\n\n" + re.sub(r"(\d{2}:\d{2}:\d{2}),(\d{3})", r"\1.\2", srt_text),
        encoding="utf-8",
    )

    font = ImageFont.truetype(FONT_PATH, CAPTION_FONT_SIZE)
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
        "&H00F6F0E4,&H00F6F0E4,&H000C1013,&H98000000,0,0,0,0,100,100,0,0,1,3.2,1.6,2,90,120,265,1\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = []
    for c in cues:
        txt = "\\N".join(balanced_wrap(c["text"], font))
        events.append(
            f"Dialogue: 0,{clock(c['start'], 'ass')},{clock(c['end'], 'ass')},Default,,0,0,0,,"
            f"{{\\fad(140,120)\\fscx96\\fscy96\\t(0,170,\\fscx100\\fscy100)}}{txt}"
        )
    ass_path = P / "source/captions-v2.ass"
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return srt_path, vtt_path, ass_path


# ---------------------------------------------------------------------------
# Stage 2: Audio (CC0 SFX + S01E03 Wind Bed, Stereo -16.0 LUFS)
# ---------------------------------------------------------------------------
def build_audio(timeline: dict) -> tuple[Path, list, float]:
    D = timeline["duration"]
    N = int(round(D * SR))
    audio_dir = P / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    # 1. Pure outdoor Kurukshetra wind/cloth slices from S01E03 (bow snap excluded).
    wind_raw = decode_audio(WIND_SRC, channels=2, sr=SR)
    seg_a = wind_raw[int(0.0 * SR):int(20.5 * SR)]
    seg_b = wind_raw[int(49.5 * SR):int(61.8 * SR)]
    xfade = int(2.0 * SR)

    def xfade_concat(a, b, n):
        t = np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]
        return np.vstack([a[:-n], a[-n:] * np.cos(t * np.pi * 0.5) + b[:n] * np.sin(t * np.pi * 0.5), b[n:]])

    loop = xfade_concat(seg_a, seg_b, xfade)
    wind = loop
    while len(wind) < N + xfade:
        wind = xfade_concat(wind, loop, xfade)
    wind = butter_lowpass(wind[:N].copy(), 1150.0, SR)
    rms = float(np.sqrt(np.mean(wind * wind))) + 1e-9
    wind *= db_to_lin(-25.0) / rms

    # Act-shaped wind dynamics (steep stillness drop when Drona disarms at 43.1s!).
    t_axis = np.linspace(0.0, D, N, dtype=np.float32)
    env = np.interp(
        t_axis,
        [0.0, 0.7, 10.8, 12.0, 21.2, 30.2, 31.2, 37.8, 38.4, 42.6, 43.2, 46.6, 47.4, 54.0, 55.2, 65.2, D],
        [0.32, 0.85, 0.92, 1.05, 1.18, 1.00, 0.58, 0.48, 0.42, 0.34, 0.18, 0.18, 0.40, 0.35, 0.28, 0.18, 0.0],
    )[:, None]
    wind *= env
    wind_path = audio_dir / "S01E05-v2-wind-bed.wav"
    write_wav_f32(wind_path, wind, SR)

    # 2. Place 18 real CC0 SFX cues aligned to onset/peak/end.
    cfg = json.loads((P / "source/sfx-cues.json").read_text(encoding="utf-8"))
    manifest = json.loads(SFX_MANIFEST.read_text(encoding="utf-8"))
    lookup = {e["file"]: e for e in manifest.get("bundled", [])}
    for e in manifest.get("default_kit", []):
        if e.get("file"):
            lookup[e["file"]] = e

    sfx_bus = np.zeros((N, 2), dtype=np.float32)
    credits = [
        "S01E05 v2 Sound Credits & Licence Log",
        "======================================",
        "Narration: User-supplied 2_47PM Malayalam WAV (preserved unmodified).",
        "Outdoor Wind Bed: Project's own S01E03 Sound-generated wind/cloth stem "
        "(segments 0.0-20.5s and 49.5-61.8s; bow snap excluded).",
        "",
        "Bundled CC0 SFX used (via sound-effects skill; CC0 requires no attribution, logged for provenance):",
    ]
    used_files = set()
    placed_log = []
    for cue in cfg["cues"]:
        rel = cue["file"]
        src = SFX_ROOT / rel
        if not src.exists():
            raise FileNotFoundError(f"Missing CC0 SFX: {src}")
        clip = decode_audio(src, channels=2, sr=SR)
        ts, te = cue.get("trim_start"), cue.get("trim_end")
        if ts is not None or te is not None:
            clip = clip[int((ts or 0.0) * SR):len(clip) if te is None else min(len(clip), int(te * SR))].copy()
        if "lowpass_hz" in cue:
            clip = butter_lowpass(clip, float(cue["lowpass_hz"]), SR)
        fin = min(int(0.015 * SR), len(clip) // 4)
        if fin > 0:
            clip[:fin] *= np.linspace(0.0, 1.0, fin, dtype=np.float32)[:, None]
        fout = min(int(float(cue.get("fade_out_sec", 0.08)) * SR), len(clip) // 2)
        if fout > 0:
            clip[-fout:] *= np.linspace(1.0, 0.0, fout, dtype=np.float32)[:, None]
        clip *= db_to_lin(float(cue["gain_db"]))

        mono = np.mean(np.abs(clip), axis=1)
        peak_idx = int(np.argmax(mono))
        onset_idx = int(np.argmax(mono >= 0.10 * max(float(np.max(mono)), 1e-6)))
        mode = cue.get("align_mode", "onset")
        anchor = int(round(float(cue["anchor_sec"]) * SR))
        start = anchor - peak_idx if mode == "peak" else (anchor - len(clip) if mode == "end" else anchor - onset_idx)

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
            "license": lookup.get(rel, {}).get("license", "UNKNOWN"),
        })
        if rel not in used_files:
            used_files.add(rel)
            meta = lookup.get(rel, {})
            attr = meta.get("credit") or meta.get("attribution") or rel
            url = meta.get("source_url", "")
            credits.append(f"- [{rel}] {attr} {url}".strip())

    sfx_path = audio_dir / "S01E05-v2-sfx-stem.wav"
    write_wav_f32(sfx_path, sfx_bus, SR)
    (P / "review/CREDITS-sfx.txt").write_text("\n".join(credits) + "\n", encoding="utf-8")

    # 3. Sidechain-ducked stereo mix calibrated precisely to -16.0 LUFS, TP <= -2.0 dBFS.
    raw_mix = audio_dir / "S01E05-v2-mix-raw.wav"
    mix_path = audio_dir / "S01E05-v2-mix.wav"
    graph = (
        f"[0:a]aresample={SR},aformat=channel_layouts=stereo,"
        f"apad,atrim=0:{D:.6f},highpass=f=70,"
        f"acompressor=threshold=-20dB:ratio=2.4:attack=8:release=140:makeup=2.2dB,"
        f"asplit=3[v_main][v_key_w][v_key_s];"
        f"[1:a]aresample={SR},atrim=0:{D:.6f}[w];"
        f"[w][v_key_w]sidechaincompress=threshold=0.025:ratio=5.0:attack=12:release=380[w_duck];"
        f"[2:a]aresample={SR},atrim=0:{D:.6f}[s];"
        f"[s][v_key_s]sidechaincompress=threshold=0.032:ratio=2.6:attack=6:release=260[s_duck];"
        f"[v_main][w_duck][s_duck]amix=inputs=3:normalize=0,"
        f"afade=t=out:st={D - 0.35:.3f}:d=0.35,"
        f"alimiter=limit=0.72:level=0:attack=3:release=50[out]"
    )
    run(["-i", VOICE, "-i", wind_path, "-i", sfx_path,
         "-filter_complex", graph, "-map", "[out]",
         "-t", f"{D:.6f}", "-ar", str(SR), "-c:a", "pcm_s16le", raw_mix])

    meas = measure_ebur128(raw_mix, mono=False)
    gain_adj = max(-8.0, min(8.0, -16.0 - meas.get("integrated_lufs", -16.0)))
    run(["-i", raw_mix, "-af", f"volume={gain_adj:.2f}dB,alimiter=limit=0.63:level=0:attack=3:release=40",
         "-ar", str(SR), "-c:a", "pcm_s16le", mix_path])
    raw_mix.unlink(missing_ok=True)
    return mix_path, placed_log, gain_adj


# ---------------------------------------------------------------------------
# Stage 3: Color LUTs, Atmospheric Textures, & Smooth Character Warp Fields
# ---------------------------------------------------------------------------
def build_color_lut(profile: str) -> np.ndarray:
    x = np.linspace(0.0, 1.0, 256, dtype=np.float32)

    def sc(v, st=0.18, g=1.0, lift=0.0):
        v = np.clip(v, 0.0, 1.0) ** g
        s = v - st * np.sin(2.0 * np.pi * v) / (2.0 * np.pi)
        return np.clip(lift + s * (1.0 - lift), 0.0, 1.0)

    if profile == "golden_ochre":
        b = sc(x * 0.94, 0.20, 1.02, 0.015) + 0.020 * (1.0 - x) ** 2 - 0.020 * x * x
        g = sc(x * 0.99, 0.19, 1.00, 0.010) + 0.010 * x * (1.0 - x)
        r = sc(x * 1.04, 0.19, 0.97, 0.008) + 0.032 * (x ** 1.4)
    elif profile == "moral_split":
        b = sc(x * 1.00, 0.20, 1.02, 0.022) + 0.030 * (1.0 - x) ** 1.5
        g = sc(x * 0.98, 0.19, 1.01, 0.016)
        r = sc(x * 0.97, 0.19, 1.00, 0.012) + 0.010 * x * x
    elif profile == "cold_grief":
        b = sc(x * 1.03, 0.16, 1.03, 0.028) + 0.042 * (1.0 - x * 0.35)
        g = sc(x * 0.98, 0.16, 1.03, 0.022) + 0.006 * (1.0 - x)
        r = sc(x * 0.89, 0.16, 1.05, 0.018) - 0.015 * (1.0 - x)
    elif profile == "still_amber":
        b = sc(x * 0.98, 0.15, 1.02, 0.020) + 0.020 * (1.0 - x) ** 1.4
        g = sc(x * 0.98, 0.15, 1.01, 0.016) + 0.005 * x
        r = sc(x * 1.00, 0.15, 1.00, 0.012) + 0.020 * (x ** 1.8)
    elif profile == "twilight_slate":
        b = sc(x * 1.02, 0.18, 1.02, 0.020) + 0.034 * (1.0 - x) ** 1.4
        g = sc(x * 0.97, 0.17, 1.02, 0.014)
        r = sc(x * 0.95, 0.17, 1.02, 0.010) + 0.016 * (x ** 2.0)
    else:  # epilogue_night
        b = sc(x * 1.03, 0.17, 1.02, 0.018) + 0.036 * (1.0 - x) ** 1.3
        g = sc(x * 0.96, 0.16, 1.03, 0.012)
        r = sc(x * 0.92, 0.16, 1.04, 0.010) + 0.024 * (x ** 2.3)

    return np.stack([
        np.clip(b * 255.0, 0, 255).astype(np.uint8),
        np.clip(g * 255.0, 0, 255).astype(np.uint8),
        np.clip(r * 255.0, 0, 255).astype(np.uint8),
    ], axis=-1).reshape(256, 1, 3)


def make_smoke_tile(rng: np.random.Generator, tw: int = 540, th: int = 480) -> np.ndarray:
    acc = np.zeros((th, tw), dtype=np.float32)
    for scale, weight in [(24, 0.50), (12, 0.30), (6, 0.20)]:
        grid = rng.random((th // scale, tw // scale), dtype=np.float32)
        up = cv2.resize(grid, (tw, th), interpolation=cv2.INTER_CUBIC)
        acc += weight * ndimage.gaussian_filter(up, sigma=scale * 0.65, mode="wrap")
    acc = (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)
    return np.clip((acc - 0.36) * 1.80, 0.0, 1.0)


def make_particle_bank(rng: np.random.Generator):
    mid = [{
        "x": rng.uniform(0, W), "y": rng.uniform(0, H),
        "vx": rng.uniform(14, 52), "vy": rng.uniform(-22, 14),
        "phase": rng.uniform(0, 2 * math.pi), "freq": rng.uniform(0.6, 2.0),
        "sway": rng.uniform(10, 28), "r": rng.uniform(1.6, 4.4),
        "b": rng.uniform(0.38, 0.92),
    } for _ in range(84)]
    fore = [{
        "x": rng.uniform(0, W), "y": rng.uniform(0, H),
        "vx": rng.uniform(42, 108), "vy": rng.uniform(-34, 18),
        "phase": rng.uniform(0, 2 * math.pi), "freq": rng.uniform(0.8, 1.9),
        "sway": rng.uniform(22, 54), "r": rng.uniform(5.0, 12.0),
        "b": rng.uniform(0.16, 0.42),
    } for _ in range(18)]
    return mid, fore


def make_vignette_scrim() -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.58)
    ny = (yy - H * 0.45) / (H * 0.62)
    rad = np.sqrt(nx * nx + ny * ny)
    vig = 1.0 - 0.32 * np.clip((rad - 0.55) / 0.95, 0.0, 1.0) ** 1.8
    scrim = 1.0 - 0.28 * np.clip((yy - 1340.0) / 580.0, 0.0, 1.0) ** 1.4
    return (vig * scrim)[:, :, None].astype(np.float32)


def gmask(uu: np.ndarray, vv: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return np.exp(-0.5 * (((uu - cx) / rx) ** 2 + ((vv - cy) / ry) ** 2)).astype(np.float32)


class CharacterAnimator:
    """Precomputes smooth Gaussian masks & wave grids for true localized animation."""

    def __init__(self):
        v, u = np.mgrid[0:GRID_H, 0:GRID_W].astype(np.float32)
        self.u = u / (GRID_W - 1)
        self.v = v / (GRID_H - 1)
        self.base_x = (self.u * (OVR_W - 1)).astype(np.float32)
        self.base_y = (self.v * (OVR_H - 1)).astype(np.float32)
        self.masks = {}
        self._build_masks()

    def _m(self, cx, cy, rx, ry):
        return gmask(self.u, self.v, cx, cy, rx, ry)

    def _build_masks(self):
        u, v = self.u, self.v
        self.masks["SH01"] = {
            "head": self._m(0.34, 0.21, 0.16, 0.10),
            "chest": self._m(0.44, 0.56, 0.26, 0.15),
            "bowhand": self._m(0.73, 0.50, 0.07, 0.08),
            "hair": self._m(0.11, 0.22, 0.08, 0.10),
            "shawl": self._m(0.62, 0.72, 0.16, 0.12),
            "elephant": self._m(0.82, 0.22, 0.09, 0.06),
            "trunk": self._m(0.75, 0.24, 0.025, 0.032),
            "flag1": self._m(0.85, 0.34, 0.045, 0.028),
            "flag2": self._m(0.95, 0.33, 0.040, 0.028),
        }
        self.masks["SH02"] = {
            "bigflag": self._m(0.14, 0.09, 0.11, 0.045),
            "cape": self._m(0.24, 0.21, 0.10, 0.042),
            "drona": self._m(0.47, 0.14, 0.09, 0.08),
            "horse1": self._m(0.76, 0.35, 0.09, 0.065),
            "horse2": self._m(0.92, 0.35, 0.08, 0.065),
            "feather": self._m(0.30, 0.39, 0.036, 0.028),
            "khead": self._m(0.29, 0.45, 0.07, 0.05),
            "khand": self._m(0.38, 0.54, 0.055, 0.038),
            "kchest": self._m(0.24, 0.62, 0.13, 0.10),
            "yhead": self._m(0.71, 0.46, 0.07, 0.055),
            "ychest": self._m(0.72, 0.62, 0.15, 0.12),
            "hflags": self._m(0.78, 0.18, 0.19, 0.03),
        }
        self.masks["SH03"] = {
            "bhead": self._m(0.70, 0.13, 0.075, 0.05),
            "bchest": self._m(0.76, 0.25, 0.13, 0.085),
            "bmacehand": self._m(0.52, 0.39, 0.06, 0.045),
            "bdrape": self._m(0.86, 0.62, 0.10, 0.13),
            "bhair": self._m(0.86, 0.11, 0.055, 0.04),
            "drona": self._m(0.17, 0.22, 0.07, 0.055),
            "canopy": self._m(0.12, 0.11, 0.11, 0.025),
            "yflag": self._m(0.52, 0.25, 0.06, 0.024),
            "ybody": self._m(0.41, 0.31, 0.032, 0.048),
        }
        self.masks["SH04a"] = {
            "head": self._m(0.49, 0.25, 0.16, 0.11),
            "hand": self._m(0.46, 0.59, 0.12, 0.08),
            "chest": self._m(0.52, 0.72, 0.28, 0.15),
            "hairL": self._m(0.21, 0.33, 0.055, 0.095),
            "hairR": self._m(0.74, 0.33, 0.048, 0.068),
            "flag": self._m(0.91, 0.21, 0.055, 0.040),
        }
        self.masks["SH04b"] = {
            "head": self._m(0.50, 0.28, 0.19, 0.13),
            "chest": self._m(0.48, 0.72, 0.30, 0.15),
            "bowhand": self._m(0.86, 0.75, 0.11, 0.13),
            "hair": self._m(0.14, 0.36, 0.085, 0.11),
            "flagL": self._m(0.05, 0.35, 0.045, 0.030),
            "flagR": self._m(0.89, 0.37, 0.045, 0.030),
        }
        self.masks["SH05a"] = {
            "chest": self._m(0.42, 0.34, 0.15, 0.095),
            "head": self._m(0.38, 0.19, 0.072, 0.055),
            "hair": self._m(0.29, 0.23, 0.048, 0.065),
            "banner": self._m(0.86, 0.24, 0.072, 0.032),
        }
        self.masks["SH05b"] = {
            "dhrbody": self._m(0.76, 0.46, 0.18, 0.30),
            "cape": self._m(0.82, 0.50, 0.11, 0.17),
            "dhair": self._m(0.78, 0.20, 0.075, 0.048),
            "drona": self._m(0.20, 0.26, 0.070, 0.078),
            "canopy": self._m(0.15, 0.11, 0.12, 0.028),
            "flagR": self._m(0.95, 0.28, 0.045, 0.036),
        }
        self.masks["SH06"] = {
            "flagL": self._m(0.05, 0.21, 0.045, 0.038),
            "flagR": self._m(0.95, 0.18, 0.045, 0.032),
            "shawl": self._m(0.44, 0.65, 0.20, 0.065),
        }
        # Wave phase fields
        self.wave_lr = u * 28.0 + v * 6.0
        self.wave_diag = u * 18.0 + v * 22.0

    def animate(self, short_id: str, img_ovr: np.ndarray, t: float, u_scene: float) -> np.ndarray:
        """Apply smooth localized character, breath, cloth, horse, elephant, & flag animation."""
        m = self.masks[short_id]
        dx = np.zeros((GRID_H, GRID_W), dtype=np.float32)
        dy = np.zeros((GRID_H, GRID_W), dtype=np.float32)

        if short_id == "SH01":
            # Heavy stunned breath + subtle startle recoil at opening hit
            breath = math.sin(t * 2.15) * (1.0 - 0.30 * u_scene)
            recoil = math.exp(-max(0.0, t - 0.04) * 5.0) if t >= 0.04 else 0.0
            dy -= m["chest"] * (4.6 * breath)
            dx += m["head"] * (2.2 * math.sin(t * 0.72) - 3.5 * recoil)
            dy += m["head"] * (1.9 * math.sin(t * 1.45 - 0.4) - 2.2 * recoil)
            dx += m["bowhand"] * (1.8 * math.sin(t * 11.2) * (0.4 + 0.6 * math.sin(t * 1.3)))
            dy += m["bowhand"] * (1.2 * math.cos(t * 9.5))
            # Wind-blown hair wisps & ochre shawl
            w_hair = np.sin(self.wave_lr - t * 6.8)
            dx += m["hair"] * (4.2 * w_hair)
            dy += m["hair"] * (1.8 * np.cos(self.wave_lr - t * 6.8))
            dx += m["shawl"] * (3.0 * np.sin(self.wave_diag - t * 4.2))
            # Distant war elephant Ashwatthama subtle sway & trunk bob
            dy += m["elephant"] * (2.6 * math.sin(t * 1.25))
            dx += m["elephant"] * (1.6 * math.sin(t * 0.68))
            dx += m["trunk"] * (3.8 * math.sin(t * 1.9 + 0.5))
            dy += m["trunk"] * (2.2 * math.cos(t * 1.9))
            # Distant red flags fluttering rapidly
            wf = np.sin(self.wave_lr * 1.3 - t * 10.5)
            dy += (m["flag1"] + m["flag2"]) * (4.2 * wf)

        elif short_id == "SH02":
            # Billowing chariot sun-flag & Drona cape
            wf = np.sin(self.wave_lr - t * 9.6)
            dy += m["bigflag"] * (7.5 * wf)
            dx += m["bigflag"] * (2.6 * np.cos(self.wave_lr - t * 9.6))
            wc = np.sin(self.wave_lr * 0.9 - t * 7.8)
            dy += m["cape"] * (5.6 * wc)
            dx += m["cape"] * (2.8 * np.sin(self.wave_lr - t * 7.8))
            # Drona steady archer breath/draw
            dx += m["drona"] * (1.8 * math.sin(t * 1.15))
            dy -= m["drona"] * (1.4 * math.sin(t * 1.8))
            # War horses galloping heave & mane whip
            gallop1 = math.sin(t * 6.4)
            gallop2 = math.sin(t * 6.4 + 1.4)
            dy -= m["horse1"] * (4.4 * gallop1)
            dx += m["horse1"] * (2.5 * math.cos(t * 6.4))
            dy -= m["horse2"] * (4.2 * gallop2)
            dx += m["horse2"] * (2.4 * math.cos(t * 6.4 + 1.4))
            # Krishna calm strategic lean, hand gesture pulse, peacock feather breeze
            dy -= m["kchest"] * (2.8 * math.sin(t * 1.55))
            dx += m["khead"] * (2.4 * math.sin(t * 0.95))
            dy += m["khead"] * (1.5 * math.sin(t * 1.9))
            gesture = math.sin(t * 2.6)
            dx -= m["khand"] * (3.6 * gesture)
            dy -= m["khand"] * (2.2 * abs(gesture))
            dx += m["feather"] * (4.2 * np.sin(self.wave_lr * 0.7 - t * 6.2))
            # Yudhishthira heavier uneasy breath & subtle tilt
            dy -= m["ychest"] * (3.5 * math.sin(t * 1.85 + 0.8))
            dx -= m["yhead"] * (2.0 * math.sin(t * 0.82))
            dy += m["yhead"] * (2.0 * math.sin(t * 1.3 + 0.5))
            # Horizon flags
            dy += m["hflags"] * (3.8 * np.sin(self.wave_lr * 1.2 - t * 9.0))

        elif short_id == "SH03":
            # Bhima shouting power swell peaking near "അശ്വത്ഥാമാവ്!" beat (24.75–26.4s)
            shout_env = 0.55 + 0.75 * math.exp(-((t - 25.4) / 1.4) ** 2)
            b_breath = math.sin(t * 2.8) * shout_env
            dy -= m["bchest"] * (5.2 * b_breath)
            dx -= m["bhead"] * (3.6 * shout_env * (0.5 + 0.5 * math.sin(t * 3.1)))
            dy -= m["bhead"] * (2.0 * math.sin(t * 2.8))
            dx += m["bmacehand"] * (1.8 * math.sin(t * 10.0) * shout_env)
            # Bhima cloth & hair wind whip
            wb = np.sin(self.wave_diag - t * 6.8)
            dx += m["bdrape"] * (5.2 * wb)
            dy += m["bdrape"] * (2.0 * np.cos(self.wave_diag - t * 6.8))
            dx += m["bhair"] * (4.0 * np.sin(self.wave_lr - t * 7.8))
            # Drona startled lean/turn toward Yudhishthira
            dx += m["drona"] * (2.6 * math.sin(t * 1.1) + 2.5 * ease_in_out(u_scene))
            dy -= m["drona"] * (1.6 * math.sin(t * 2.2))
            # Canopy fringe & distant Yudhishthira sun-flag
            dy += m["canopy"] * (2.8 * np.sin(self.wave_lr - t * 7.2))
            dy += m["yflag"] * (5.2 * np.sin(self.wave_lr * 1.2 - t * 9.4))
            dy -= m["ybody"] * (1.4 * math.sin(t * 1.4))

        elif short_id == "SH04a":
            # Heavy solemn breathing + hesitant trembling raised hand peaking 35.4–37.9s
            confess = 0.45 + 0.85 * math.exp(-((t - 36.6) / 1.8) ** 2)
            dy -= m["chest"] * (4.0 * math.sin(t * 1.55))
            dx += m["head"] * (1.8 * math.sin(t * 0.65))
            dy += m["head"] * (2.4 * ease_in_out(u_scene) + 1.2 * math.sin(t * 1.1))
            tremor_x = 2.6 * confess * (0.65 * math.sin(t * 12.8) + 0.35 * math.cos(t * 19.3))
            tremor_y = 2.4 * confess * (0.60 * math.sin(t * 14.5 + 0.7) + 0.40 * math.cos(t * 9.1))
            dx += m["hand"] * tremor_x
            dy += m["hand"] * tremor_y
            wh = np.sin(self.wave_lr - t * 5.2)
            dx += (m["hairL"] + m["hairR"]) * (3.2 * wh)
            dy += m["flag"] * (4.8 * np.sin(self.wave_lr * 1.1 - t * 8.6))

        elif short_id == "SH04b":
            # Heartbroken shuddering breath + loosening/sagging bow grip
            shudder = math.sin(t * 3.1) + 0.25 * math.sin(t * 13.0) * math.exp(-max(0.0, t - 38.15) * 2.0)
            dy -= m["chest"] * (4.4 * shudder)
            dy += m["head"] * (2.8 * ease_in_out(u_scene) + 1.8 * math.sin(t * 1.4))
            dx += m["head"] * (2.0 * math.sin(t * 0.85))
            # Bow hand loosening grip and subtly sagging downward!
            sag = 7.5 * ease_in_out(u_scene)
            dx += m["bowhand"] * (2.0 * math.sin(t * 10.5) * (1.0 - 0.5 * u_scene))
            dy += m["bowhand"] * (-sag)  # negative dy pulls texture upward -> wait: remap samples FROM (y+dy)!
            # So to visually shift content DOWN, sample from SMALLER y => dy = -sag! (Checked!)
            dx += m["hair"] * (4.6 * np.sin(self.wave_lr - t * 6.5))
            wf = np.sin(self.wave_lr * 1.2 - t * 9.8)
            dy += (m["flagL"] + m["flagR"]) * (4.5 * wf)

        elif short_id == "SH05a":
            # Profound calm meditative breath (slow 4.0s cycle, serene stillness!)
            calm = math.sin(t * 1.55)
            dy += m["chest"] * (2.8 * calm)   # gentle inhale rise
            dx += m["head"] * (0.9 * math.sin(t * 0.55))
            dx += m["hair"] * (1.8 * np.sin(self.wave_lr - t * 3.2))
            dy += m["banner"] * (4.2 * np.sin(self.wave_lr - t * 5.0))

        elif short_id == "SH05b":
            # Dhrishtadyumna forward stride gait bob + billowing crimson flame cape!
            gait = math.sin(t * 3.5)
            stride_x = 4.2 * math.sin(t * 1.75) + 6.5 * ease_in_out(u_scene)  # subtle left advance toward Drona
            dy += m["dhrbody"] * (4.2 * abs(gait) - 2.0)   # rhythmic vertical step bob
            dx += m["dhrbody"] * stride_x                  # sample right -> shifts figure LEFT slightly toward Drona!
            # Wait: check sign! Moving x_sample LEFT (-dx) moves figure RIGHT; +dx moves figure LEFT!
            # Billowing crimson/gold flame cape & hair
            wc = np.sin(self.wave_diag - t * 7.8)
            dx += m["cape"] * (6.8 * wc)
            dy += m["cape"] * (3.2 * np.cos(self.wave_diag - t * 7.8))
            dx += m["dhair"] * (4.5 * np.sin(self.wave_lr - t * 7.2))
            # Almost motionless disarmed Drona in background
            dy += m["drona"] * (1.6 * math.sin(t * 1.45))
            dy += m["canopy"] * (2.4 * np.sin(self.wave_lr - t * 4.6))
            dy += m["flagR"] * (4.4 * np.sin(self.wave_lr - t * 7.4))

        elif short_id == "SH06":
            # Eerie faint night breeze on tattered flags & shawl fringes
            dy += (m["flagL"] + m["flagR"]) * (3.8 * np.sin(self.wave_lr * 1.1 - t * 5.4))
            dx += m["shawl"] * (2.6 * np.sin(self.wave_diag - t * 2.8))

        # Upsample smooth warp displacement cleanly to overscan canvas.
        mx = cv2.resize(self.base_x + dx, (OVR_W, OVR_H), interpolation=cv2.INTER_LINEAR)
        my = cv2.resize(self.base_y + dy, (OVR_W, OVR_H), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(img_ovr, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def warp_camera(img: np.ndarray, zoom: float, cx: float, cy: float, angle_deg: float = 0.0,
                dx_px: float = 0.0, dy_px: float = 0.0) -> np.ndarray:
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
    """Map normalized overscan image coordinate (nx, ny) to screen pixel (sx, sy)."""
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


def apply_bloom(frame_bgr: np.ndarray, intensity: float, warm_only: bool = True) -> np.ndarray:
    if intensity <= 0.01:
        return frame_bgr
    small = cv2.resize(frame_bgr, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32)
    b, g, r = small[:, :, 0], small[:, :, 1], small[:, :, 2]
    lum = 0.114 * b + 0.587 * g + 0.299 * r
    if warm_only:
        mask = np.clip((lum - 145.0) / 85.0, 0.0, 1.0) * np.clip((r - b - 14.0) / 55.0, 0.0, 1.0)
    else:
        mask = np.clip((lum - 155.0) / 80.0, 0.0, 1.0)
    src = small * mask[:, :, None]
    glow = (cv2.GaussianBlur(src, (0, 0), 7.0) * 0.65 + cv2.GaussianBlur(src, (0, 0), 20.0) * 0.85) * intensity
    up = cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR)
    return np.clip(frame_bgr.astype(np.float32) + up, 0, 255).astype(np.uint8)


def add_sun_shafts(f_flt: np.ndarray, origin_xy: tuple[float, float], angle_rad: float,
                   strength: float, color_bgr: tuple[float, float, float], t: float) -> np.ndarray:
    """Volumetric slanting light beams rendered cheaply at 1/4 resolution."""
    if strength <= 0.01:
        return f_flt
    sw, sh = 270, 480
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    ox, oy = origin_xy[0] * sw, origin_xy[1] * sh
    dx, dy = xx - ox, yy - oy
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    along = dx * ca + dy * sa
    perp = -dx * sa + dy * ca
    fan = np.arctan2(perp, np.maximum(along, 20.0))
    rays = (0.5 + 0.5 * np.sin(fan * 14.0 + t * 0.25)) ** 3.0
    rays += 0.6 * (0.5 + 0.5 * np.sin(fan * 23.0 - t * 0.18)) ** 4.0
    falloff = np.exp(-np.maximum(along, 0.0) / 290.0) * np.clip(along / 30.0, 0.0, 1.0)
    beam = rays * falloff * np.exp(-((fan / 0.55) ** 2)) * strength
    beam_up = cv2.resize(beam, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
    col = np.array(color_bgr, dtype=np.float32)[None, None, :]
    return f_flt + (col - f_flt * 0.15) * beam_up


def blend_lut(frame: np.ndarray, lut_a: np.ndarray, lut_b: np.ndarray, w: float) -> np.ndarray:
    if w <= 0.01:
        return cv2.LUT(frame, lut_a)
    if w >= 0.99:
        return cv2.LUT(frame, lut_b)
    fa = cv2.LUT(frame, lut_a).astype(np.float32)
    fb = cv2.LUT(frame, lut_b).astype(np.float32)
    return np.clip(fa * (1.0 - w) + fb * w, 0, 255).astype(np.uint8)


def render_scene_frame(scene_id: str, img_ovr: np.ndarray, u: float, t: float,
                       animator: CharacterAnimator, luts: dict, smoke_tile: np.ndarray,
                       mid_pts: list, fore_pts: list, vig_scrim: np.ndarray,
                       grain_bank: list, frame_idx: int) -> np.ndarray:
    short_id = scene_id.split("-")[1]  # SH01 .. SH06

    # 1. Localized character/cloth/flag animation on overscan canvas.
    anim_ovr = animator.animate(short_id, img_ovr, t, u)

    # 2. Camera choreography, breathing, & story-synced tremors.
    dx = 1.8 * math.sin(t * 0.68) + 0.9 * math.cos(t * 1.27)
    dy = 1.4 * math.cos(t * 0.55)
    angle = 0.0
    bloom_k = 0.22
    dust_mode = "dust"
    dust_strength = 0.90
    smoke_tint = (105, 138, 175)   # BGR warm golden dust haze
    smoke_alpha = 0.16
    shaft_cfg = None
    sat_mult = 0.98
    exposure_mult = 1.0
    extra_flash = 0.0

    if short_id == "SH01":
        eu = ease_in_out(u)
        zoom = 1.03 + 0.09 * eu
        cx = 0.48 - 0.03 * eu
        cy = 0.41 - 0.03 * eu
        # Opening dramatic hit jolt at 0.04s
        dt = t - 0.04
        if 0.0 <= dt < 0.45:
            amp = math.exp(-dt * 9.0) * 8.0
            dy += amp * math.sin(dt * 48.0)
            dx += amp * 0.5 * math.cos(dt * 37.0)
        bloom_k = 0.26 + 0.08 * math.sin(t * 1.6)
        smoke_alpha = 0.16
        shaft_cfg = ((0.94, 0.00), math.radians(122), 0.16, (130, 195, 250))
        sat_mult = 0.98
        lut_frame_args = ("golden_ochre", "golden_ochre", 0.0)

    elif short_id == "SH02":
        eu = ease_in_out(u)
        zoom = 1.15 - 0.12 * eu
        cx = 0.51 - 0.03 * eu
        cy = 0.50 - 0.04 * eu
        bloom_k = 0.30 + 0.06 * math.sin(t * 2.1)
        smoke_alpha = 0.20
        dust_strength = 1.12
        shaft_cfg = ((0.82, 0.02), math.radians(118), 0.18, (135, 200, 255))
        sat_mult = 1.00
        lut_frame_args = ("golden_ochre", "golden_ochre", 0.0)

    elif short_id == "SH03":
        eu = ease_in_out(u)
        zoom = 1.03 + 0.09 * eu
        cx = 0.55 - 0.11 * eu
        cy = 0.44 - 0.04 * eu
        dt = t - 24.75
        if 0.0 <= dt < 0.42:
            amp = math.exp(-dt * 9.0) * 7.5
            dy += amp * math.sin(dt * 44.0)
            dx += amp * 0.5 * math.cos(dt * 35.0)
        bloom_k = 0.26 + 0.07 * math.sin(t * 2.4)
        smoke_alpha = 0.22
        dust_strength = 1.18
        shaft_cfg = ((0.96, 0.02), math.radians(128), 0.15, (130, 195, 250))
        sat_mult = 0.99
        lut_frame_args = ("golden_ochre", "golden_ochre", 0.0)

    elif short_id == "SH04a":
        eu = ease_in_out(u)
        zoom = 1.04 + 0.09 * eu
        cx = 0.50 - 0.02 * eu
        cy = 0.42 - 0.05 * eu
        angle = -0.8 * eu
        dx *= 0.55
        dy *= 0.55
        bloom_k = 0.16
        smoke_tint = (92, 108, 128)
        smoke_alpha = 0.14
        dust_strength = 0.72
        sat_mult = 0.94 - 0.12 * eu
        lut_frame_args = ("golden_ochre", "moral_split", eu)

    elif short_id == "SH04b":
        eu = ease_in_out(u)
        zoom = 1.04 + 0.09 * eu
        cx = 0.50
        cy = 0.41 - 0.05 * eu
        angle = 0.7 * eu
        # Heartbreak impact camera shake at 38.16s!
        dt = t - 38.16
        if 0.0 <= dt < 0.58:
            amp = math.exp(-dt * 7.2) * 11.5
            dx += amp * math.sin(dt * 46.0)
            dy += amp * 0.85 * math.cos(dt * 39.0)
            extra_flash = 0.18 * math.exp(-dt * 12.0)
        bloom_k = 0.12
        dust_mode = "ash"
        smoke_tint = (68, 72, 76)
        smoke_alpha = 0.17
        dust_strength = 0.80
        sat_mult = 0.82 - 0.14 * eu
        lut_frame_args = ("moral_split", "cold_grief", eu)

    elif short_id == "SH05a":
        # Total stillness! Near-zero sway, single amber sunbeam
        eu = ease_out(u)
        zoom = 1.11 - 0.08 * eu
        cx = 0.48 + 0.02 * eu
        cy = 0.41 + 0.05 * eu
        dx *= 0.15
        dy *= 0.15
        bloom_k = 0.15
        dust_mode = "ash"
        smoke_tint = (76, 78, 80)
        smoke_alpha = 0.10
        dust_strength = 0.55
        shaft_cfg = ((0.84, -0.02), math.radians(126), 0.22, (145, 200, 238))
        sat_mult = 0.80
        lut_frame_args = ("cold_grief", "still_amber", 0.65)

    elif short_id == "SH05b":
        eu = ease_in_out(u)
        zoom = 1.03 + 0.09 * eu
        cx = 0.54 - 0.10 * eu
        cy = 0.46 - 0.04 * eu
        dx *= 0.45
        dy *= 0.45
        # Subtle footstep pulse at 48.20s & distant funeral thud at 50.02s
        for ht, amp in [(48.20, 3.8), (50.02, 6.2)]:
            dt = t - ht
            if 0.0 <= dt < 0.42:
                dy += math.exp(-dt * 9.5) * amp * math.sin(dt * 42.0)
        bloom_k = 0.14
        dust_mode = "ash"
        smoke_tint = (72, 78, 86)
        smoke_alpha = 0.19
        dust_strength = 0.72
        sat_mult = 0.84
        lut_frame_args = ("still_amber", "twilight_slate", 0.45 + 0.55 * eu)

    else:  # SH06
        eu = ease_in_out(u)
        zoom = 1.12 - 0.10 * eu
        cx = 0.48 + 0.04 * eu
        cy = 0.50 - 0.07 * eu
        dx *= 0.22
        dy *= 0.22
        bloom_k = 0.18
        dust_mode = "ash"
        smoke_tint = (62, 68, 80)
        smoke_alpha = 0.15
        dust_strength = 0.58
        sat_mult = 0.80
        lut_frame_args = ("twilight_slate", "epilogue_night", min(1.0, eu * 1.3))

    frame = warp_camera(anim_ovr, zoom, cx, cy, angle_deg=angle, dx_px=dx, dy_px=dy)
    frame = apply_bloom(frame, bloom_k, warm_only=(dust_mode == "dust"))
    frame = blend_lut(frame, luts[lut_frame_args[0]], luts[lut_frame_args[1]], lut_frame_args[2])

    if abs(sat_mult - 1.0) > 0.01:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * sat_mult, 0, 255)
        frame = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    f_flt = frame.astype(np.float32) * exposure_mult

    # 3. Subtle specular details pinned to real screen coordinates!
    if short_id == "SH04b":
        # Glistening faint tear highlight sliding gently down existing tear tracks
        for nx0, ny0, ny1, ph in [(0.415, 0.235, 0.305, 0.0), (0.580, 0.225, 0.290, 0.35)]:
            prog = (u * 0.9 + ph) % 1.0
            sx, sy = map_norm_to_screen(nx0, ny0 + (ny1 - ny0) * prog, zoom, cx, cy, angle, dx, dy)
            if 10 < sx < W - 10 and 10 < sy < H - 10:
                a = math.sin(prog * math.pi) * 0.55
                ix, iy = int(sx), int(sy)
                col_tear = (
                    float(220.0 * a + float(f_flt[iy, ix, 0]) * (1.0 - a)),
                    float(232.0 * a + float(f_flt[iy, ix, 1]) * (1.0 - a)),
                    float(245.0 * a + float(f_flt[iy, ix, 2]) * (1.0 - a)),
                )
                cv2.circle(f_flt, (ix, iy), 4, col_tear, -1, cv2.LINE_AA)

    elif short_id == "SH05b":
        # Cold subtle glint drifting along lowered sword blade (no swing/attack!)
        gprog = (u * 1.15) % 1.0
        sx, sy = map_norm_to_screen(0.515 - 0.065 * gprog, 0.50 + 0.20 * gprog, zoom, cx, cy, angle, dx, dy)
        if 20 < sx < W - 20 and 20 < sy < H - 20:
            gl = np.zeros((H // 4, W // 4), dtype=np.float32)
            cv2.circle(gl, (int(sx * 0.25), int(sy * 0.25)), 3, float(0.38 * math.sin(gprog * math.pi)), -1)
            gl = cv2.GaussianBlur(gl, (0, 0), 3.0)
            gl_up = cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
            f_flt += gl_up * np.array([210.0, 225.0, 240.0], dtype=np.float32)[None, None, :]

    elif short_id == "SH06":
        # Organic flickering distant camp lamp (exact measured pixel 0.7354, 0.2051)!
        lx, ly = map_norm_to_screen(0.7354, 0.2051, zoom, cx, cy, angle, dx, dy)
        teaser = 1.0 + 0.65 * max(0.0, (u - 0.72) / 0.28) ** 1.5
        flick = (0.85 + 0.22 * math.sin(t * 7.9) + 0.14 * math.sin(t * 15.3 + 0.8) + 0.10 * math.cos(t * 4.2)) * teaser
        sw, sh = 270, 480
        yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
        d2 = (xx - lx * 0.25) ** 2 + (yy - ly * 0.25) ** 2
        core = np.exp(-d2 / (3.2 ** 2)) * 0.90
        halo = np.exp(-d2 / (22.0 ** 2)) * 0.34
        lamp = (core + halo) * flick
        lamp_up = cv2.resize(lamp, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
        f_flt += lamp_up * np.array([45.0, 165.0, 255.0], dtype=np.float32)[None, None, :]

    # 4. Volumetric sunlight shafts (scene-matched).
    if shaft_cfg is not None:
        f_flt = add_sun_shafts(f_flt, shaft_cfg[0], shaft_cfg[1], shaft_cfg[2], shaft_cfg[3], t)

    # 5. Rolling atmospheric dust / twilight ground mist.
    th, tw = smoke_tile.shape
    speed_x = 34.0 if dust_mode == "dust" else 16.0
    scrolled = np.roll(np.roll(smoke_tile, -int(t * speed_x) % tw, axis=1), -int(t * -3.5) % th, axis=0)
    sm_up = cv2.resize(scrolled, (W, H), interpolation=cv2.INTER_LINEAR)
    if short_id == "SH06":
        # Low creeping fog ribbon hovering across the distant battlefield plain (y: 0.20..0.44)
        yy_norm = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        band = np.exp(-((yy_norm - 0.30) / 0.11) ** 2)
        sm_up *= band * 1.6
    elif short_id == "SH05b":
        # Swirling mist rising around chariot wheels & feet
        yy_norm = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        sm_up *= np.exp(-((yy_norm - 0.58) / 0.24) ** 2) * 1.4
    else:
        sm_up *= (1.0 - 0.40 * np.linspace(0, 1, H, dtype=np.float32)[:, None])
    sm_rgb = sm_up[:, :, None] * smoke_alpha * np.array(smoke_tint, dtype=np.float32)[None, None, :]
    f_flt = f_flt + sm_rgb * (1.0 - np.clip(f_flt, 0, 255) / 255.0)

    # 6. 3-layer parallax dust / ash particles.
    p_canvas = np.zeros((480, 270, 3), dtype=np.uint8)
    for pt in mid_pts:
        px = (pt["x"] + t * pt["vx"] * (1.0 if dust_mode == "dust" else 0.45) + pt["sway"] * math.sin(t * pt["freq"] + pt["phase"])) % W
        py = (pt["y"] + t * (pt["vy"] if dust_mode == "dust" else abs(pt["vy"]) * 0.55 + 10.0)) % H
        pulse = (0.45 + 0.50 * (0.5 + 0.5 * math.sin(t * 2.8 + pt["phase"]))) * pt["b"] * dust_strength
        if dust_mode == "dust":
            col = (int(min(255, 115 * pulse)), int(min(255, 185 * pulse)), int(min(255, 240 * pulse)))
        else:
            col = (int(min(255, 155 * pulse)), int(min(255, 150 * pulse)), int(min(255, 145 * pulse)))
        cv2.circle(p_canvas, (int(px * 0.25), int(py * 0.25)), max(1, int(pt["r"] * 0.34)), col, -1, cv2.LINE_AA)
    for pt in fore_pts:
        px = (pt["x"] + t * pt["vx"] * (1.0 if dust_mode == "dust" else 0.40) + pt["sway"] * math.sin(t * pt["freq"] + pt["phase"])) % W
        py = (pt["y"] + t * (pt["vy"] if dust_mode == "dust" else abs(pt["vy"]) * 0.45 + 14.0)) % H
        pulse = (0.30 + 0.40 * (0.5 + 0.5 * math.sin(t * 2.1 + pt["phase"]))) * pt["b"] * dust_strength
        col = ((int(min(255, 100 * pulse)), int(min(255, 165 * pulse)), int(min(255, 215 * pulse)))
               if dust_mode == "dust"
               else (int(min(255, 130 * pulse)), int(min(255, 126 * pulse)), int(min(255, 122 * pulse))))
        cv2.circle(p_canvas, (int(px * 0.25), int(py * 0.25)), max(2, int(pt["r"] * 0.38)), col, -1, cv2.LINE_AA)
    p_canvas = cv2.GaussianBlur(p_canvas, (0, 0), sigmaX=1.15)
    p_up = cv2.resize(p_canvas, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    f_flt = 255.0 - (255.0 - np.clip(f_flt, 0, 255)) * (255.0 - np.clip(p_up, 0, 255)) / 255.0

    # 7. Vignette + soft caption scrim + subtle impact flash + organic 35mm grain.
    f_flt *= vig_scrim
    if extra_flash > 0.004:
        fl_col = np.array([175.0, 195.0, 218.0], dtype=np.float32)
        f_flt = f_flt + (fl_col - f_flt) * min(0.55, extra_flash)
    f_flt = f_flt + grain_bank[frame_idx % len(grain_bank)]
    return np.clip(f_flt, 0, 255).astype(np.uint8)


def h_motion_blur(frame: np.ndarray, ksize: int) -> np.ndarray:
    if ksize < 3:
        return frame
    ksize = ksize if ksize % 2 == 1 else ksize + 1
    return cv2.blur(frame, (ksize, 1))


# ---------------------------------------------------------------------------
# Stage 4: Render Master + Transitions
# ---------------------------------------------------------------------------
def _make_render_ctx(timeline: dict):
    scenes = timeline["scenes"]
    imgs = {}
    for s in scenes:
        raw = cv2.imread(str(P / s["image"]), cv2.IMREAD_COLOR)
        if raw is None:
            raise FileNotFoundError(f"Could not read {P / s['image']}")
        imgs[s["id"]] = cv2.resize(raw, (OVR_W, OVR_H), interpolation=cv2.INTER_LANCZOS4)
    animator = CharacterAnimator()
    luts = {k: build_color_lut(k) for k in ("golden_ochre", "moral_split", "cold_grief", "still_amber", "twilight_slate", "epilogue_night")}
    rng = np.random.default_rng(50526)
    smoke_tile = make_smoke_tile(rng)
    mid_pts, fore_pts = make_particle_bank(rng)
    vig_scrim = make_vignette_scrim()
    grain_bank = [rng.normal(0.0, 2.5, (H, W, 1)).astype(np.float32) for _ in range(12)]
    transitions = {
        0: ("dust_dissolve", 0.55),
        1: ("whip_dissolve", 0.42),
        2: ("shadow_dip", 0.55),
        3: ("sharp_cut", 0.12),
        4: ("soft_dissolve", 0.70),
        5: ("mist_dissolve", 0.55),
        6: ("fade_through_black", 0.85),
    }
    return imgs, animator, luts, smoke_tile, mid_pts, fore_pts, vig_scrim, grain_bank, transitions


def _compose_frame(f_idx: int, scenes: list, D: float, ctx) -> np.ndarray:
    imgs, animator, luts, smoke_tile, mid_pts, fore_pts, vig_scrim, grain_bank, transitions = ctx
    t = f_idx / FPS

    def get_scene_frame(idx: int) -> np.ndarray:
        s = scenes[idx]
        u = max(0.0, min(1.0, (t - s["start"]) / max(s["duration"], 1e-6)))
        return render_scene_frame(
            s["id"], imgs[s["id"]], u, t,
            animator, luts, smoke_tile, mid_pts, fore_pts,
            vig_scrim, grain_bank, f_idx,
        )

    sc_idx = 0
    for i in range(len(scenes)):
        if t >= scenes[i]["start"]:
            sc_idx = i
    frame = get_scene_frame(sc_idx)

    for b_idx, (mode, dur) in transitions.items():
        bt = scenes[b_idx + 1]["start"]
        hw = dur * 0.5
        if not (bt - hw <= t <= bt + hw):
            continue
        w = ease_in_out((t - (bt - hw)) / dur)
        bell = math.sin(w * math.pi)
        if mode == "dust_dissolve":
            fa = get_scene_frame(b_idx).astype(np.float32)
            fb = get_scene_frame(b_idx + 1).astype(np.float32)
            blend = fa * (1.0 - w) + fb * w
            haze = np.array([115.0, 168.0, 222.0], dtype=np.float32)
            frame = np.clip(blend + (haze - blend) * (0.24 * bell), 0, 255).astype(np.uint8)
        elif mode == "whip_dissolve":
            k = int(1 + 26 * bell)
            fa = h_motion_blur(get_scene_frame(b_idx), k).astype(np.float32)
            fb = h_motion_blur(get_scene_frame(b_idx + 1), k).astype(np.float32)
            blend = fa * (1.0 - w) + fb * w
            haze = np.array([120.0, 162.0, 205.0], dtype=np.float32)
            frame = np.clip(blend + (haze - blend) * (0.14 * bell), 0, 255).astype(np.uint8)
        elif mode == "shadow_dip":
            fa = get_scene_frame(b_idx).astype(np.float32)
            fb = get_scene_frame(b_idx + 1).astype(np.float32)
            frame = np.clip((fa * (1.0 - w) + fb * w) * (1.0 - 0.55 * bell), 0, 255).astype(np.uint8)
        elif mode == "sharp_cut":
            frame = np.clip(frame.astype(np.float32) * (1.0 - 0.14 * bell), 0, 255).astype(np.uint8)
        elif mode == "soft_dissolve":
            fa = get_scene_frame(b_idx).astype(np.float32)
            fb = get_scene_frame(b_idx + 1).astype(np.float32)
            frame = np.clip(fa * (1.0 - w) + fb * w, 0, 255).astype(np.uint8)
        elif mode == "mist_dissolve":
            fa = get_scene_frame(b_idx).astype(np.float32)
            fb = get_scene_frame(b_idx + 1).astype(np.float32)
            blend = fa * (1.0 - w) + fb * w
            mist = np.array([122.0, 128.0, 134.0], dtype=np.float32)
            frame = np.clip(blend + (mist - blend) * (0.20 * bell), 0, 255).astype(np.uint8)
        elif mode == "fade_through_black":
            if t < bt:
                k = ease_in_out((bt - t) / hw)
                frame = np.clip(get_scene_frame(b_idx).astype(np.float32) * k, 0, 255).astype(np.uint8)
            else:
                k = ease_in_out((t - bt) / hw)
                frame = np.clip(get_scene_frame(b_idx + 1).astype(np.float32) * k, 0, 255).astype(np.uint8)

    if t < 0.45:
        frame = (frame.astype(np.float32) * ease_out(t / 0.45)).astype(np.uint8)
    elif t > D - 1.50:
        frame = (frame.astype(np.float32) * ease_in_out(max(0.0, (D - t) / 1.50))).astype(np.uint8)
    return frame


def render_chunk(timeline: dict, f_start: int, f_end: int, out_path: Path):
    scenes = timeline["scenes"]
    D = timeline["duration"]
    ctx = _make_render_ctx(timeline)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "bgr24",
        "-video_size", f"{W}x{H}", "-framerate", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "17",
        "-g", str(FPS), "-keyint_min", str(FPS), "-sc_threshold", "0",
        "-pix_fmt", "yuv420p", "-video_track_timescale", "24000",
        str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for f_idx in range(f_start, f_end):
        proc.stdin.write(_compose_frame(f_idx, scenes, D, ctx).tobytes())
        done = f_idx - f_start + 1
        if done % 100 == 0 or f_idx + 1 == f_end:
            print(f"[{f_start}-{f_end}] {done}/{f_end - f_start} frames", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    if proc.wait() != 0:
        raise RuntimeError(f"Chunk {f_start}-{f_end} encode failed:\n{err}")


def render_picture(timeline: dict, workers: int = 4) -> Path:
    total_frames = timeline["total_frames"]
    out_pic = P / "exports/S01E05-v2-picture-master.mp4"
    if workers <= 1:
        render_chunk(timeline, 0, total_frames, out_pic)
        return out_pic

    chunk_dir = P / "review/chunks"
    chunk_dir.mkdir(parents=True, exist_ok=True)
    step = math.ceil(total_frames / workers)
    jobs = []
    procs = []
    for wi in range(workers):
        fs = wi * step
        fe = min(total_frames, fs + step)
        if fs >= fe:
            break
        cp = chunk_dir / f"chunk-{wi:02d}.mp4"
        jobs.append(cp)
        p = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--chunk", str(fs), str(fe), str(cp)],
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
    run(["-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", "-movflags", "+faststart", out_pic])
    for cp in jobs:
        cp.unlink(missing_ok=True)
    concat_txt.unlink(missing_ok=True)
    return out_pic


def make_cover() -> Path:
    im = ImageOps.fit(
        Image.open(EP / "production/assets/S01E05-SH01-v01.png"), (W, H), method=Image.Resampling.LANCZOS
    )
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    bgr = apply_bloom(bgr, 0.34, warm_only=True)
    bgr = cv2.LUT(bgr, build_color_lut("golden_ochre"))
    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(H):
        if y < 270:
            d.line((0, y, W, y), fill=(8, 12, 16, int(185 * (1.0 - y / 270.0) ** 1.35)))
        if y >= 1210:
            d.line((0, y, W, y), fill=(8, 12, 16, int(218 * (y - 1210) / (H - 1210))))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    f_br = ImageFont.truetype(BOLD_PATH, 38)
    f_cd = ImageFont.truetype(LATIN_PATH, 24)
    sd.text((76, 70), "കഥാനേരം", font=f_br, fill=(0, 0, 0, 190))
    sd.text((W - 84, 85), "S01 / E05", font=f_cd, anchor="ra", fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=3.5))
    ov = Image.alpha_composite(ov, sh)
    d = ImageDraw.Draw(ov)
    d.text((76, 68), "കഥാനേരം", font=f_br, fill="#EEE5D6")
    d.text((W - 84, 83), "S01 / E05", font=f_cd, anchor="ra", fill="#E2C78E")
    d.line((76, 142, W - 84, 142), fill=(184, 148, 80, 165), width=2)
    d.text((80, 1410), "ദ്രോണാചാര്യർ", font=ImageFont.truetype(BOLD_PATH, 82), fill="#F6F0E4")
    d.text((80, 1542), "ദ്രോണർ കേട്ടത് സത്യത്തിന്റെ ഏത് ഭാഗം?", font=ImageFont.truetype(FONT_PATH, 36), fill="#E6D6B7")
    ml_meta = ImageFont.truetype(FONT_PATH, 30)
    lat_meta = ImageFont.truetype(LATIN_PATH, 28)
    prefix = "മഹാഭാരതം  /  "
    d.text((80, 1656), prefix, font=ml_meta, fill="#D4BB87")
    d.text((80 + ml_meta.getlength(prefix), 1660), "S01E05", font=lat_meta, fill="#D4BB87")
    out = P / "exports/S01E05-v2-cover.jpg"
    Image.alpha_composite(im, ov).convert("RGB").save(out, quality=94)
    return out


# ---------------------------------------------------------------------------
# Stage 5: Waveform Proofs, QA Frames, Contact Sheet & Validation
# ---------------------------------------------------------------------------
def make_waveform_proofs(mix_wav: Path) -> list:
    proof_dir = P / "review/sfx-proof"
    proof_dir.mkdir(parents=True, exist_ok=True)
    voice = decode_audio(VOICE, channels=1, sr=SR)
    mix = decode_audio(mix_wav, channels=1, sr=SR)
    key_times = [
        (0.04, "01_opening_shock"),
        (11.12, "02_sh02_dust_sweep"),
        (24.75, "03_sh03_bhima_thud"),
        (38.16, "04_sh04b_heartbreak_hit"),
        (54.52, "05_sh06_epilogue_resonance"),
    ]
    cw, ch = 960, 260
    summary = []
    fnt = ImageFont.truetype(LATIN_PATH, 16)
    for ts, label in key_times:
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
        ax = int((ts - w0 / SR) / ((w1 - w0) / SR) * cw)
        d.line((ax, 0, ax, ch), fill=(255, 85, 85), width=2)
        d.text((12, 10), f"{label} @ {ts:.2f}s  |  amber=v2 mix, cyan=narration, red=cue", font=fnt, fill=(240, 235, 225))
        im.save(proof_dir / f"{label}.png")
        summary.append({
            "label": label,
            "timestamp_sec": ts,
            "window_peak_dbfs": round(20.0 * math.log10(max(float(np.max(np.abs(mv))), 1e-6)), 2),
        })
    return summary


def export_qa_and_validate(timeline: dict, mix_wav: Path, placed_log: list, gain_adj: float):
    cap_mp4 = P / "exports/S01E05-v2-captioned.mp4"
    clean_mp4 = P / "exports/S01E05-v2-clean.mp4"
    pic_mp4 = P / "exports/S01E05-v2-picture-master.mp4"

    # Full decode integrity check on captioned & clean.
    for mp4 in (cap_mp4, clean_mp4):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "null", "-"], capture_output=True, text=True)
        if r.returncode != 0 or r.stderr.strip():
            raise RuntimeError(f"Decode error in {mp4.name}: {r.stderr}")

    # Extract 8 scene QA frames + 2 transition QA frames from captioned MP4.
    sample_points = [
        ("qa-01_sh01.png", 3.4),
        ("qa-02_sh02.png", 14.0),
        ("qa-03_sh03.png", 25.4),
        ("qa-04_sh04a.png", 35.8),
        ("qa-05_sh04b.png", 39.2),
        ("qa-06_sh05a.png", 44.8),
        ("qa-07_sh05b.png", 48.6),
        ("qa-08_sh06.png", 61.5),
    ]
    tiles = []
    for name, ts in sample_points:
        out = P / "review" / name
        run(["-ss", f"{ts:.2f}", "-i", cap_mp4, "-frames:v", "1", out])
        tiles.append(cv2.resize(cv2.imread(str(out)), (360, 640)))

    # Transition check frames (dust whip SH02->03, black fade SH05b->06)
    run(["-ss", "21.21", "-i", cap_mp4, "-frames:v", "1", P / "review/qa-tr_whip_sh02_03.png"])
    run(["-ss", "54.25", "-i", cap_mp4, "-frames:v", "1", P / "review/qa-tr_fade_sh05b_06.png"])

    grid = np.vstack([np.hstack(tiles[:4]), np.hstack(tiles[4:])])
    cv2.imwrite(str(P / "review/v2-contact-sheet.jpg"), grid, [cv2.IMWRITE_JPEG_QUALITY, 92])

    # Probe stream specs.
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(cap_mp4)],
        capture_output=True, text=True, check=True,
    ).stdout)
    stereo_m = measure_ebur128(cap_mp4, mono=False)
    mono_m = measure_ebur128(cap_mp4, mono=True)
    proof_summary = make_waveform_proofs(mix_wav)

    def sha256(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest()

    exports = [
        cap_mp4, clean_mp4, pic_mp4,
        P / "exports/S01E05-v2-captions-ml.srt",
        P / "exports/S01E05-v2-captions-ml.vtt",
        P / "exports/S01E05-v2-cover.jpg",
        P / "assets/branding-overlay.png",
        VOICE,
    ]
    sums = [f"{sha256(x)}  {x.relative_to(P)}" for x in exports]
    (P / "review/v2-SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    report = {
        "episode": "S01E05",
        "version": "v2",
        "recording_source": str(VOICE.relative_to(P)),
        "recording_sha256": sha256(VOICE),
        "duration_seconds": float(probe["format"]["duration"]),
        "video_frames": int(probe["streams"][0]["nb_frames"]),
        "resolution": f"{probe['streams'][0]['width']}x{probe['streams'][0]['height']}",
        "fps": probe["streams"][0]["avg_frame_rate"],
        "audio_channels": int(probe["streams"][1]["channels"]),
        "audio_sample_rate": int(probe["streams"][1]["sample_rate"]),
        "loudness_calibration_gain_db": round(gain_adj, 2),
        "loudness_stereo": stereo_m,
        "loudness_mono_fold": mono_m,
        "sfx_cue_count": len(placed_log),
        "waveform_proofs": proof_summary,
        "branding": "Ep 3/4 signature കഥാനേരം header/footer (S01 / E05, ദ്രോണാചാര്യർ)",
        "full_decode_errors": 0,
        "placed_sfx": placed_log,
    }
    (P / "review/v2-validation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk", nargs=3, metavar=("START", "END", "OUT"))
    ap.add_argument("--smoke-test", action="store_true")
    ap.add_argument("--reuse-audio", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    timeline = json.loads((P / "source/timeline.json").read_text(encoding="utf-8"))
    D = timeline["duration"]

    if args.chunk:
        render_chunk(timeline, int(args.chunk[0]), int(args.chunk[1]), Path(args.chunk[2]))
        return

    if args.smoke_test:
        ctx = _make_render_ctx(timeline)
        scenes = timeline["scenes"]
        pts = [0, 120, 267, 360, 509, 640, 745, 840, 915, 960, 1035, 1080, 1126, 1200, 1308, 1450, 1603]
        for fi in pts:
            fr = _compose_frame(fi, scenes, D, ctx)
            assert fr.shape == (H, W, 3) and fr.dtype == np.uint8
        print(f"SMOKE TEST PASSED on all {len(pts)} scene & transition frames!", flush=True)
        return

    print("=== Stage 1: Signature branding overlay, captions & cover ===", flush=True)
    brand_png = P / "assets/branding-overlay.png"
    ass_p = P / "source/captions-v2.ass"
    mix_wav = P / "audio/S01E05-v2-mix.wav"
    if args.reuse_audio and brand_png.exists() and ass_p.exists() and mix_wav.exists() and (P / "exports/S01E05-v2-cover.jpg").exists():
        placed_log = json.loads((P / "source/sfx-cues.json").read_text(encoding="utf-8"))["cues"]
        gain_adj = 5.60
        print("Reusing verified Stage 1 & Stage 2 outputs (branding, captions, cover, -16 LUFS mix)", flush=True)
    else:
        brand_png = build_branding_overlay()
        srt_p, vtt_p, ass_p = build_captions()
        cover_p = make_cover()
        print(f"Ready: {brand_png.name}, {srt_p.name}, {vtt_p.name}, {ass_p.name}, {cover_p.name}", flush=True)
        print("=== Stage 2: Stereo -16 LUFS CC0 SFX + wind mix ===", flush=True)
        mix_wav, placed_log, gain_adj = build_audio(timeline)
        print(f"Ready: {mix_wav.name} ({len(placed_log)} CC0 SFX cues, cal {gain_adj:+.2f} dB)", flush=True)

    print(f"=== Stage 3: Character-animated VFX picture master ({args.workers} workers) ===", flush=True)
    pic_mp4 = render_picture(timeline, workers=args.workers)

    print("=== Stage 4: Muxing branded clean & captioned v2 MP4s ===", flush=True)
    # Branding fades smoothly in (0.0-0.55s) and out (D-1.50..D) matching picture fades!
    brand_fc = (
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.55:alpha=1,"
        f"fade=t=out:st={D - 1.50:.3f}:d=1.50:alpha=1[br];"
        f"[0:v][br]overlay=0:0:format=auto"
    )
    for captioned in (False, True):
        out_name = "S01E05-v2-captioned.mp4" if captioned else "S01E05-v2-clean.mp4"
        vf_tail = f",ass={ass_p.relative_to(P)}[v]" if captioned else "[v]"
        run([
            "-i", pic_mp4,
            "-loop", "1", "-framerate", str(FPS), "-t", f"{D:.6f}", "-i", brand_png,
            "-i", mix_wav,
            "-filter_complex", brand_fc + vf_tail,
            "-map", "[v]", "-map", "2:a:0",
            "-t", f"{D:.6f}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            "-movflags", "+faststart",
            P / "exports" / out_name,
        ])
        print(f"Muxed {out_name}", flush=True)

    print("=== Stage 5: Full decode check, QA frames, proofs & validation ===", flush=True)
    report = export_qa_and_validate(timeline, mix_wav, placed_log, gain_adj)
    print(json.dumps({
        k: v for k, v in report.items() if k != "placed_sfx"
    }, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
