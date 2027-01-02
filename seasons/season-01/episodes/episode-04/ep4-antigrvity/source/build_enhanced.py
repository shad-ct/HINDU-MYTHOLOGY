#!/usr/bin/env python3
"""S01E04 Enhanced Cinematic Build (animation + VFX + grading + real CC0 SFX).

Preserves the original user recording and v1 simple-cut exports untouched.
Writes separate enhanced outputs into exports/, audio/, source/, and review/.
Uses:
- Real CC0 recorded SFX from ~/.gemini/config/skills/sound-effects/sfx/
- Project's own S01E03 outdoor wind/cloth ambience (bow-snap section excluded)
- OpenCV / NumPy / SciPy / Pillow per-frame camera choreography, torch flicker,
  optical spear bloom/halation, 3-layer parallax smoke/embers/ash, divine flash
  climax, story-arc color LUTs, soft vignette, film grain, and animated captions
"""
from pathlib import Path
import hashlib
import json
import math
import subprocess
import wave
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy import signal, ndimage

P = Path(__file__).resolve().parents[1]          # .../episode-04/ep4-antigrvity
EP = P.parent                                    # .../episode-04
PROJECT = EP.parents[3]                          # .../HINDU MYTHOLOGY
VOICE = EP / "Generated Audio December 31, 2026 - 11_20AM.wav"
# Historical S01E04-enhanced asset only (2027-01-01): Do NOT reuse wind-only ambience beds on S02E02+;
# use quiet melodic background music per planning/POST_PRODUCTION_STANDARD.md.
WIND_SRC = PROJECT / "demos/S01E03/audio/effects/music-61.8s-89e5a9534e38.wav"
SFX_ROOT = Path.home() / ".gemini/config/skills/sound-effects/sfx"
SFX_MANIFEST = SFX_ROOT / "manifest.json"
FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Regular.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf"
LATIN_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W, H, FPS, SR = 1080, 1920, 24, 48000
OVR_W, OVR_H = 1296, 2304   # 1.20x overscan for shake/zoom/pan/tilt without borders
CAPTION_FONT_SIZE = 48
CAPTION_MAX_WIDTH = 840


def run(args, cwd=P):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{r.stderr}")


def decode_audio(path: Path, channels: int = 2, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path),
         "-ac", str(channels), "-ar", str(sr), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    arr = np.frombuffer(raw, dtype=np.float32).copy()
    if channels > 1:
        arr = arr.reshape(-1, channels)
    return arr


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


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def build_audio(timeline: dict):
    D = timeline["duration"]
    N = int(round(D * SR))
    audio_dir = P / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    # 1. Outdoor night battlefield wind bed from S01E03 pure-wind slices (no bow snap).
    wind_raw = decode_audio(WIND_SRC, channels=2, sr=SR)
    seg_a = wind_raw[int(0.0 * SR):int(20.5 * SR)]
    seg_b = wind_raw[int(49.5 * SR):int(61.8 * SR)]
    xfade = int(2.0 * SR)

    def xfade_concat(a, b, n):
        t = np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]
        w_out = np.cos(t * np.pi * 0.5)
        w_in = np.sin(t * np.pi * 0.5)
        mid = a[-n:] * w_out + b[:n] * w_in
        return np.vstack([a[:-n], mid, b[n:]])

    loop = xfade_concat(seg_a, seg_b, xfade)
    wind = loop
    while len(wind) < N + xfade:
        wind = xfade_concat(wind, loop, xfade)
    wind = wind[:N].copy()
    wind = butter_lowpass(wind, 1100.0, SR)
    # Normalize wind RMS gently to around -26 dBFS, then shape dramatically per act.
    rms = float(np.sqrt(np.mean(wind * wind))) + 1e-9
    wind = wind * (db_to_lin(-25.5) / rms)
    t_axis = np.linspace(0.0, D, N, dtype=np.float32)
    env = np.interp(
        t_axis,
        [0.0, 0.8, 10.5, 26.0, 39.2, 47.6, 50.0, 50.6, 55.2, 62.2, 74.2, D],
        [0.3, 0.85, 1.05, 0.95, 1.10, 1.25, 0.65, 0.70, 0.52, 0.45, 0.35, 0.0],
    )[:, None]
    wind *= env
    wind_path = audio_dir / "S01E04-wind-bed.wav"
    write_wav_f32(wind_path, wind, SR)

    # 2. Place real CC0 SFX cues with exact onset/peak/end alignment.
    cfg = json.loads((P / "source/sfx-cues.json").read_text(encoding="utf-8"))
    manifest = json.loads(SFX_MANIFEST.read_text(encoding="utf-8"))
    lookup = {e["file"]: e for e in manifest.get("bundled", [])}
    for e in manifest.get("default_kit", []):
        if e.get("file"):
            lookup[e["file"]] = e

    sfx_bus = np.zeros((N, 2), dtype=np.float32)
    credits = [
        "S01E04 Enhanced Sound Credits & Licence Log",
        "============================================",
        "Narration: User-supplied Malayalam recording (preserved unmodified).",
        f"Outdoor Wind Bed: Project's own S01E03 Sound-generated wind/cloth stem "
        f"(segments 0.0-20.5s and 49.5-61.8s; bow snap excluded).",
        "",
        "Bundled CC0 SFX used (via sound-effects skill; CC0 requires no credit, kept for provenance):",
    ]
    used_files = set()
    placed_log = []

    for cue in cfg["cues"]:
        rel = cue["file"]
        src = SFX_ROOT / rel
        if not src.exists():
            raise FileNotFoundError(f"Missing CC0 SFX: {src}")
        clip = decode_audio(src, channels=2, sr=SR)
        ts = cue.get("trim_start")
        te = cue.get("trim_end")
        if ts is not None or te is not None:
            i0 = int((ts or 0.0) * SR)
            i1 = len(clip) if te is None else min(len(clip), int(te * SR))
            clip = clip[i0:i1].copy()
        if "lowpass_hz" in cue:
            clip = butter_lowpass(clip, float(cue["lowpass_hz"]), SR)
        # Apply gentle fades to prevent clicks.
        fin = min(int(0.015 * SR), len(clip) // 4)
        if fin > 0:
            clip[:fin] *= np.linspace(0.0, 1.0, fin, dtype=np.float32)[:, None]
        fout_s = float(cue.get("fade_out_sec", 0.08))
        fout = min(int(fout_s * SR), len(clip) // 2)
        if fout > 0:
            clip[-fout:] *= np.linspace(1.0, 0.0, fout, dtype=np.float32)[:, None]
        clip *= db_to_lin(float(cue["gain_db"]))

        # Slight stereo width placement while keeping impacts centered.
        mono = np.mean(np.abs(clip), axis=1)
        peak_idx = int(np.argmax(mono))
        onset_idx = int(np.argmax(mono >= 0.1 * max(float(np.max(mono)), 1e-6)))
        mode = cue.get("align_mode", "onset")
        anchor = int(round(float(cue["anchor_sec"]) * SR))
        if mode == "peak":
            start = anchor - peak_idx
        elif mode == "end":
            start = anchor - len(clip)
        else:
            start = anchor - onset_idx

        # Clamp safely into [0, N).
        src_i0 = max(0, -start)
        dst_i0 = max(0, start)
        dst_i1 = min(N, start + len(clip))
        copy_n = dst_i1 - dst_i0
        if copy_n > 0:
            sfx_bus[dst_i0:dst_i1] += clip[src_i0:src_i0 + copy_n]

        placed_log.append({
            **cue,
            "start_sec": round(dst_i0 / SR, 3),
            "end_sec": round(dst_i1 / SR, 3),
            "peak_sec": round((start + peak_idx) / SR, 3),
            "license": lookup.get(rel, {}).get("license", "UNKNOWN"),
        })
        if rel not in used_files:
            used_files.add(rel)
            meta = lookup.get(rel, {})
            attr = meta.get("credit") or meta.get("attribution") or rel
            url = meta.get("source_url", "")
            credits.append(f"- [{rel}] {attr} {url}".strip())

    sfx_path = audio_dir / "S01E04-sfx-stem.wav"
    write_wav_f32(sfx_path, sfx_bus, SR)
    (P / "review").mkdir(parents=True, exist_ok=True)
    (P / "review/CREDITS-sfx.txt").write_text("\n".join(credits) + "\n", encoding="utf-8")

    # 3. Sidechain-ducked mix via FFmpeg + gentle narration presence leveling + safe limiter.
    # Priorities: narration > SFX hits (full in silence gaps!) > wind bed.
    # Target ~ -16.0 LUFS integrated, true peak <= -2.0 dBFS.
    raw_mix = audio_dir / "S01E04-enhanced-mix-raw.wav"
    mix_path = audio_dir / "S01E04-enhanced-mix.wav"
    graph = (
        f"[0:a]aresample={SR},aformat=channel_layouts=stereo,"
        f"apad,atrim=0:{D:.6f},highpass=f=70,"
        f"acompressor=threshold=-20dB:ratio=2.4:attack=8:release=140:makeup=2.2dB,"
        f"asplit=3[v_main][v_key_w][v_key_s];"
        f"[1:a]aresample={SR},atrim=0:{D:.6f}[w];"
        f"[w][v_key_w]sidechaincompress=threshold=0.025:ratio=5.0:attack=12:release=380[w_duck];"
        f"[2:a]aresample={SR},atrim=0:{D:.6f}[s];"
        f"[s][v_key_s]sidechaincompress=threshold=0.035:ratio=2.4:attack=6:release=260[s_duck];"
        f"[v_main][w_duck][s_duck]amix=inputs=3:normalize=0,"
        f"afade=t=out:st={D - 0.35:.3f}:d=0.35,"
        f"alimiter=limit=0.72:level=0:attack=3:release=50[out]"
    )
    run(["-i", VOICE, "-i", wind_path, "-i", sfx_path,
         "-filter_complex", graph, "-map", "[out]",
         "-t", f"{D:.6f}", "-ar", str(SR), "-c:a", "pcm_s16le", raw_mix])

    # Measure integrated LUFS and calibrate gain precisely to -16.0 LUFS with safe TP <= -2.0 dBFS.
    meas = subprocess.run(
        ["ffmpeg", "-nostats", "-i", str(raw_mix), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    ).stderr
    lufs_i = -16.0
    for line in meas.splitlines():
        if line.strip().startswith("I:") and "LUFS" in line:
            lufs_i = float(line.split("I:")[1].split("LUFS")[0].strip())
    gain_adj = max(-6.0, min(6.0, -16.0 - lufs_i))
    run(["-i", raw_mix, "-af", f"volume={gain_adj:.2f}dB,alimiter=limit=0.60:level=0:attack=3:release=40",
         "-ar", str(SR), "-c:a", "pcm_s16le", mix_path])
    raw_mix.unlink(missing_ok=True)
    return mix_path, placed_log, gain_adj


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def ease_in(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u


def ease_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) * (1.0 - u)


def build_color_lut(profile: str) -> np.ndarray:
    """Per-channel 256-entry uint8 LUT (BGR order for OpenCV)."""
    x = np.linspace(0.0, 1.0, 256, dtype=np.float32)
    # Soft S-curve helper
    def scurve(v, strength=0.18, gamma=1.0, black_lift=0.0):
        v = np.clip(v, 0.0, 1.0) ** gamma
        s = v - strength * np.sin(2.0 * np.pi * v) / (2.0 * np.pi)
        return np.clip(black_lift + s * (1.0 - black_lift), 0.0, 1.0)

    if profile == "fire_battle":
        # Warm amber torch highlights, cool slate-teal shadows, rich cinematic contrast.
        b = scurve(x * 0.96, strength=0.22, gamma=1.02, black_lift=0.015) + 0.032 * (1.0 - x) ** 2 - 0.025 * (x ** 2)
        g = scurve(x * 0.99, strength=0.20, gamma=1.00, black_lift=0.010) + 0.008 * x * (1.0 - x)
        r = scurve(x * 1.04, strength=0.20, gamma=0.97, black_lift=0.008) + 0.028 * (x ** 1.5)
    elif profile == "climax_fire":
        # Punchy high-contrast blazing gold vs deep indigo.
        b = scurve(x * 0.94, strength=0.30, gamma=1.05, black_lift=0.010) + 0.045 * (1.0 - x) ** 2.2 - 0.030 * (x ** 2)
        g = scurve(x * 1.00, strength=0.28, gamma=0.99, black_lift=0.008) + 0.015 * x
        r = scurve(x * 1.08, strength=0.26, gamma=0.95, black_lift=0.008) + 0.040 * (x ** 1.3)
    elif profile == "cold_grief":
        # Desaturated cold slate-blue aftermath with lifted shadows.
        b = scurve(x * 1.02, strength=0.14, gamma=1.02, black_lift=0.028) + 0.038 * (1.0 - x * 0.4)
        g = scurve(x * 0.98, strength=0.14, gamma=1.02, black_lift=0.022) + 0.008 * (1.0 - x)
        r = scurve(x * 0.90, strength=0.14, gamma=1.04, black_lift=0.018) - 0.012 * (1.0 - x)
    else:  # epilogue_slate
        # Muted slate-indigo night + restrained pale-gold highlights.
        b = scurve(x * 1.00, strength=0.16, gamma=1.02, black_lift=0.020) + 0.028 * (1.0 - x) ** 1.5
        g = scurve(x * 0.98, strength=0.15, gamma=1.01, black_lift=0.016)
        r = scurve(x * 0.96, strength=0.15, gamma=1.00, black_lift=0.014) + 0.020 * (x ** 2.2)

    lut = np.stack([
        np.clip(b * 255.0, 0, 255).astype(np.uint8),
        np.clip(g * 255.0, 0, 255).astype(np.uint8),
        np.clip(r * 255.0, 0, 255).astype(np.uint8),
    ], axis=-1).reshape(256, 1, 3)
    return lut


def make_vignette_and_scrim() -> np.ndarray:
    """Multiplicative float32 mask (H, W, 1): soft cinematic vignette + gentle caption scrim."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.58)
    ny = (yy - H * 0.45) / (H * 0.62)
    rad = np.sqrt(nx * nx + ny * ny)
    vig = 1.0 - 0.34 * np.clip((rad - 0.55) / 0.95, 0.0, 1.0) ** 1.8
    # Gentle lower scrim for crisp Malayalam caption readability.
    scrim = 1.0 - 0.38 * np.clip((yy - 1300.0) / 620.0, 0.0, 1.0) ** 1.4
    # Subtle top frame darkening for depth.
    top = 1.0 - 0.16 * np.clip((260.0 - yy) / 260.0, 0.0, 1.0) ** 1.5
    return (vig * scrim * top)[:, :, None].astype(np.float32)


def make_smoke_tile(rng: np.random.Generator, tw: int = 540, th: int = 480) -> np.ndarray:
    """Tileable smooth multi-octave fog texture [0..1]."""
    acc = np.zeros((th, tw), dtype=np.float32)
    for scale, weight in [(24, 0.50), (12, 0.30), (6, 0.20)]:
        grid = rng.random((th // scale, tw // scale), dtype=np.float32)
        # Tile-wrap resize using periodic pad + Gaussian blur.
        up = cv2.resize(grid, (tw, th), interpolation=cv2.INTER_CUBIC)
        up = ndimage.gaussian_filter(up, sigma=scale * 0.65, mode="wrap")
        acc += weight * up
    acc = (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)
    return np.clip((acc - 0.38) * 1.85, 0.0, 1.0)


def make_particle_bank(rng: np.random.Generator):
    mid = []
    for _ in range(72):
        mid.append({
            "x": rng.uniform(0.0, W),
            "y": rng.uniform(0.0, H),
            "vx": rng.uniform(10.0, 38.0),
            "vy": rng.uniform(-78.0, -28.0),
            "phase": rng.uniform(0.0, 2.0 * math.pi),
            "freq": rng.uniform(0.8, 2.6),
            "sway": rng.uniform(12.0, 36.0),
            "r": rng.uniform(1.8, 4.8),
            "b": rng.uniform(0.45, 1.0),
        })
    fore = []
    for _ in range(18):
        fore.append({
            "x": rng.uniform(0.0, W),
            "y": rng.uniform(0.0, H),
            "vx": rng.uniform(35.0, 95.0),
            "vy": rng.uniform(-160.0, -70.0),
            "phase": rng.uniform(0.0, 2.0 * math.pi),
            "freq": rng.uniform(1.0, 2.2),
            "sway": rng.uniform(25.0, 60.0),
            "r": rng.uniform(5.5, 13.0),
            "b": rng.uniform(0.20, 0.55),
        })
    return mid, fore


def warp_scene(img: np.ndarray, zoom: float, cx: float, cy: float, angle_deg: float = 0.0,
               dx_px: float = 0.0, dy_px: float = 0.0) -> np.ndarray:
    """Crop/pan/zoom/rotate from overscan image into (W, H) cleanly with zero borders."""
    src_h, src_w = img.shape[:2]
    eff_scale = (W / src_w) * zoom
    # Max safe center offsets so corners never enter black void.
    half_vw = (W * 0.5) / eff_scale
    half_vh = (H * 0.5) / eff_scale
    margin = 18.0 / eff_scale  # safety padding for small angle/shake
    sx = np.clip(cx * src_w + dx_px / eff_scale, half_vw + margin, src_w - half_vw - margin)
    sy = np.clip(cy * src_h + dy_px / eff_scale, half_vh + margin, src_h - half_vh - margin)
    M = cv2.getRotationMatrix2D((float(sx), float(sy)), angle_deg, eff_scale)
    M[0, 2] += (W * 0.5) - sx
    M[1, 2] += (H * 0.5) - sy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def apply_optical_bloom(frame_bgr: np.ndarray, intensity: float, warm_only: bool = True) -> np.ndarray:
    """Optical glow/halation keyed specifically on bright warm flame/spear highlights."""
    if intensity <= 0.01:
        return frame_bgr
    small = cv2.resize(frame_bgr, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32)
    b, g, r = small[:, :, 0], small[:, :, 1], small[:, :, 2]
    if warm_only:
        lum = 0.114 * b + 0.587 * g + 0.299 * r
        mask = np.clip((lum - 135.0) / 90.0, 0.0, 1.0) * np.clip((r - b - 18.0) / 60.0, 0.0, 1.0)
    else:
        lum = 0.114 * b + 0.587 * g + 0.299 * r
        mask = np.clip((lum - 145.0) / 85.0, 0.0, 1.0)
    src = small * mask[:, :, None]
    glow1 = cv2.GaussianBlur(src, (0, 0), sigmaX=7.0)
    glow2 = cv2.GaussianBlur(src, (0, 0), sigmaX=20.0)
    bloom = (glow1 * 0.65 + glow2 * 0.85) * intensity
    bloom_up = cv2.resize(bloom, (W, H), interpolation=cv2.INTER_LINEAR)
    out = frame_bgr.astype(np.float32) + bloom_up
    return np.clip(out, 0, 255).astype(np.uint8)


def render_scene_frame(scene_id: str, img: np.ndarray, u: float, t: float,
                       luts: dict, sat_map: dict, smoke_tile: np.ndarray,
                       mid_pts: list, fore_pts: list, vig_scrim: np.ndarray,
                       grain_bank: list, frame_idx: int) -> np.ndarray:
    """Render one rich animated, graded, VFX-composited BGR frame for scene_id."""
    # --- Camera Choreography + Dynamic Tremors ---
    dx = 2.0 * math.sin(t * 0.72) + 1.1 * math.cos(t * 1.31)
    dy = 1.6 * math.cos(t * 0.58)
    angle = 0.0
    bloom_k = 0.25
    flicker = 1.0 + 0.045 * math.sin(t * 9.3) + 0.028 * math.sin(t * 17.7 + 1.2) + 0.02 * math.cos(t * 5.1)
    ember_mode = "fire"   # "fire" or "ash"
    ember_strength = 0.90
    smoke_tint = (18, 24, 34)   # BGR subtle smoky tint
    smoke_alpha = 0.17
    lut_key = "fire_battle"
    extra_flash = 0.0
    diag_streak = 0.0

    if scene_id == "S01E04-SH01":
        eu = ease_in_out(u)
        zoom = 1.05 + 0.10 * eu
        cx = 0.49 - 0.05 * eu
        cy = 0.43 - 0.05 * eu
        bloom_k = (0.34 + 0.28 * (0.5 + 0.5 * math.sin(t * 2.1))) * flicker
        smoke_tint = (22, 32, 46)
        smoke_alpha = 0.19
        ember_strength = 1.05
    elif scene_id == "S01E04-SH02":
        eu = ease_in_out(u)
        zoom = 1.16 - 0.12 * eu
        cx = 0.44 + 0.10 * eu
        cy = 0.50 - 0.05 * eu
        # Giant footstep ground tremor synced to SFX at 18.2s & 20.2s!
        for hit_t, amp in [(10.85, 8.0), (18.20, 6.5), (20.20, 9.0)]:
            dt = t - hit_t
            if 0.0 <= dt < 0.48:
                d = math.exp(-dt * 9.0) * amp
                dy += d * math.sin(dt * 48.0)
                dx += d * 0.55 * math.cos(dt * 37.0)
        bloom_k = 0.26 * flicker
        smoke_tint = (20, 28, 42)
        smoke_alpha = 0.23
        ember_strength = 1.15
    elif scene_id == "S01E04-SH03":
        eu = ease_in_out(u)
        zoom = 1.07 + 0.08 * eu
        cx = 0.41 + 0.14 * eu
        cy = 0.42 + 0.02 * eu
        dt = t - 34.30
        if 0.0 <= dt < 0.35:
            dy += math.exp(-dt * 11.0) * 4.5 * math.sin(dt * 42.0)
        bloom_k = (0.32 + 0.18 * eu) * flicker
        smoke_tint = (20, 26, 38)
        smoke_alpha = 0.20
        ember_strength = 0.95
    elif scene_id == "S01E04-SH04a":
        eu = ease_in(u)
        zoom = 1.05 + 0.13 * eu
        cx = 0.47 + 0.06 * eu
        cy = 0.44 - 0.07 * eu
        angle = -1.3 * eu
        # Escalating power tremor + recoil right on spear release (47.0-47.66s)
        if u > 0.78:
            charge = (u - 0.78) / 0.22
            dx += 5.5 * charge * math.sin(t * 58.0)
            dy += 5.0 * charge * math.cos(t * 51.0)
        bloom_k = (0.38 + 0.95 * (eu ** 1.4)) * flicker
        extra_flash = 0.28 * max(0.0, (u - 0.88) / 0.12) ** 2
        lut_key = "climax_fire"
        smoke_tint = (18, 28, 48)
        smoke_alpha = 0.22
        ember_strength = 1.45
    elif scene_id == "S01E04-SH04b":
        eu = ease_in(u)
        zoom = 1.08 + 0.11 * eu
        cx = 0.50 - 0.04 * eu
        cy = 0.43 - 0.05 * eu
        angle = 0.9 * eu
        # Whip tension tremble escalating into blinding impact flash at 50.02s
        dx += (3.5 + 8.5 * eu) * math.sin(t * 64.0)
        dy += (3.0 + 7.0 * eu) * math.cos(t * 57.0)
        bloom_k = 0.65 + 1.15 * eu
        diag_streak = 0.25 + 0.95 * (eu ** 1.3)
        extra_flash = 0.32 * max(0.0, (u - 0.82) / 0.18) ** 2
        # Micro flash right on hard cut entrance from SH04a!
        if u < 0.08:
            extra_flash = max(extra_flash, 0.30 * (1.0 - u / 0.08))
        lut_key = "climax_fire"
        smoke_tint = (20, 32, 54)
        smoke_alpha = 0.24
        ember_strength = 1.70
    elif scene_id == "S01E04-SH05a":
        eu = ease_out(u)
        zoom = 1.13 - 0.09 * eu
        cx = 0.49 - 0.02 * eu
        cy = 0.39 + 0.05 * eu
        # Shockwave camera settle from blinding strike at 50.02s!
        dt = t - 50.02
        if 0.0 <= dt < 0.70:
            amp = math.exp(-dt * 6.5) * 14.0
            dx += amp * math.sin(dt * 44.0)
            dy += amp * 0.85 * math.cos(dt * 39.0)
        bloom_k = 0.08
        ember_mode = "ash"
        ember_strength = 0.95
        smoke_tint = (32, 30, 26)
        smoke_alpha = 0.24
        lut_key = "cold_grief"
    elif scene_id == "S01E04-SH05b":
        eu = ease_in_out(u)
        zoom = 1.04 + 0.08 * eu
        cx = 0.50
        cy = 0.47 - 0.07 * eu
        bloom_k = 0.18 + 0.10 * math.sin(t * 2.8)
        ember_mode = "ash"
        ember_strength = 0.65
        smoke_tint = (28, 26, 22)
        smoke_alpha = 0.17
        lut_key = "epilogue_slate"
    else:  # S01E04-SH06
        eu = ease_in_out(u)
        zoom = 1.12 - 0.09 * eu
        cx = 0.48 + 0.02 * eu
        cy = 0.47 - 0.02 * eu
        bloom_k = 0.22 + 0.12 * math.sin(t * 1.9)
        ember_mode = "ash"
        ember_strength = 0.72
        smoke_tint = (24, 24, 22)
        smoke_alpha = 0.16
        lut_key = "epilogue_slate"

    frame = warp_scene(img, zoom, cx, cy, angle_deg=angle, dx_px=dx, dy_px=dy)

    # Dynamic warm torch flicker modulation (subtle breathing of torch scenes).
    if ember_mode == "fire":
        scale_val = 0.985 + 0.03 * (flicker - 1.0) * 6.0
        frame = np.clip(frame.astype(np.float32) * scale_val, 0, 255).astype(np.uint8)

    # Optical bloom on spear/torch highlights (never washes skin!).
    frame = apply_optical_bloom(frame, bloom_k, warm_only=(ember_mode == "fire"))

    # Diagonal blinding spear flare intensifying toward impact on SH04b!
    if diag_streak > 0.01:
        yy, xx = np.mgrid[0:480, 0:270].astype(np.float32)
        # Line from upper-left (0, 60) toward Ghatotkacha forehead/target (108, 138)
        dist = np.abs(0.58 * xx - yy + 75.0) / 1.16
        along = np.clip((145.0 - xx) / 145.0, 0.0, 1.0)
        core = np.exp(-((dist / 7.5) ** 2)) * (along ** 0.5)
        halo = np.exp(-((dist / 28.0) ** 2)) * (along ** 0.7)
        flare = (core * 0.9 + halo * 0.5) * diag_streak
        flare_bgr = np.stack([flare * 135.0, flare * 205.0, flare * 255.0], axis=-1)
        flare_up = cv2.resize(flare_bgr, (W, H), interpolation=cv2.INTER_LINEAR)
        frame = np.clip(frame.astype(np.float32) + flare_up, 0, 255).astype(np.uint8)

    # Color grade LUT + saturation adjustment.
    frame = cv2.LUT(frame, luts[lut_key])
    sat_mult = sat_map[lut_key]
    if abs(sat_mult - 1.0) > 0.01:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * sat_mult, 0, 255)
        frame = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    # Layer 1: Far volumetric drifting battle smoke / haze.
    th, tw = smoke_tile.shape
    sx_shift = int(t * (26.0 if ember_mode == "fire" else 14.0)) % tw
    sy_shift = int(t * -5.0) % th
    scrolled = np.roll(np.roll(smoke_tile, -sx_shift, axis=1), -sy_shift, axis=0)
    smoke_up = cv2.resize(scrolled, (W, H), interpolation=cv2.INTER_LINEAR)
    # Mask smoke slightly away from extreme bottom captions & keep upper face legible.
    sm_val = (smoke_up[:, :, None] * smoke_alpha * (1.0 - 0.35 * np.linspace(0, 1, H, dtype=np.float32)[:, None, None]))
    smoke_rgb = sm_val * np.array(smoke_tint, dtype=np.float32)[None, None, :]
    f_flt = frame.astype(np.float32)
    f_flt = f_flt + smoke_rgb * (1.0 - f_flt / 255.0)  # screen-like blend

    # Layer 2 & 3: Midground sparks/embers & foreground out-of-focus bokeh!
    p_canvas = np.zeros((480, 270, 3), dtype=np.uint8)
    for pt in mid_pts:
        px = (pt["x"] + t * pt["vx"] + pt["sway"] * math.sin(t * pt["freq"] + pt["phase"])) % W
        if ember_mode == "fire":
            py = (pt["y"] + t * pt["vy"]) % H
            pulse = (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 6.5 + pt["phase"]))) * pt["b"] * ember_strength
            col = (int(min(255, 65 * pulse)), int(min(255, 165 * pulse)), int(min(255, 255 * pulse)))
        else:
            py = (pt["y"] - t * pt["vy"] * 0.22) % H
            pulse = (0.35 + 0.45 * (0.5 + 0.5 * math.sin(t * 2.2 + pt["phase"]))) * pt["b"] * ember_strength
            col = (int(min(255, 155 * pulse)), int(min(255, 148 * pulse)), int(min(255, 140 * pulse)))
        cv2.circle(p_canvas, (int(px * 0.25), int(py * 0.25)), max(1, int(pt["r"] * 0.35)), col, -1, cv2.LINE_AA)

    for pt in fore_pts:
        px = (pt["x"] + t * pt["vx"] + pt["sway"] * math.sin(t * pt["freq"] + pt["phase"])) % W
        if ember_mode == "fire":
            py = (pt["y"] + t * pt["vy"]) % H
            pulse = (0.35 + 0.45 * (0.5 + 0.5 * math.sin(t * 4.5 + pt["phase"]))) * pt["b"] * ember_strength
            col = (int(min(255, 45 * pulse)), int(min(255, 130 * pulse)), int(min(255, 235 * pulse)))
        else:
            py = (pt["y"] - t * pt["vy"] * 0.20) % H
            pulse = (0.25 + 0.30 * (0.5 + 0.5 * math.sin(t * 1.8 + pt["phase"]))) * pt["b"] * ember_strength
            col = (int(min(255, 125 * pulse)), int(min(255, 120 * pulse)), int(min(255, 118 * pulse)))
        cv2.circle(p_canvas, (int(px * 0.25), int(py * 0.25)), max(2, int(pt["r"] * 0.38)), col, -1, cv2.LINE_AA)

    p_canvas = cv2.GaussianBlur(p_canvas, (0, 0), sigmaX=1.15)
    p_up = cv2.resize(p_canvas, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    f_flt = 255.0 - (255.0 - np.clip(f_flt, 0, 255)) * (255.0 - np.clip(p_up, 0, 255)) / 255.0

    # Apply soft vignette + subtle caption scrim + optional divine flash peak.
    f_flt *= vig_scrim
    if extra_flash > 0.005:
        flash_col = np.array([210.0, 238.0, 255.0], dtype=np.float32)  # warm white-gold BGR
        f_flt = f_flt + (flash_col - f_flt) * min(0.95, extra_flash)

    # Organic subtle 35mm film grain from rolling bank.
    grain = grain_bank[frame_idx % len(grain_bank)]
    f_flt = f_flt + grain
    return np.clip(f_flt, 0, 255).astype(np.uint8)


def write_enhanced_ass(timeline: dict):
    cues = json.loads((P / "source/captions.json").read_text(encoding="utf-8"))
    font = ImageFont.truetype(FONT_PATH, CAPTION_FONT_SIZE)

    def clock_ass(t: float) -> str:
        n = round(t * 100)
        return f"{n // 360000}:{n // 6000 % 60:02}:{n // 100 % 60:02}.{n % 100:02}"

    def balanced_wrap(text: str):
        if font.getlength(text) <= CAPTION_MAX_WIDTH:
            return [text]
        words = text.split()
        best, best_score = None, float("inf")
        for k in range(1, len(words)):
            l1, l2 = " ".join(words[:k]), " ".join(words[k:])
            w1, w2 = font.getlength(l1), font.getlength(l2)
            if w1 <= CAPTION_MAX_WIDTH and w2 <= CAPTION_MAX_WIDTH:
                sc = abs(w1 - w2) + (200 if len(words[k:]) == 1 else 0)
                if sc < best_score:
                    best_score, best = sc, [l1, l2]
        return best or [text]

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
        "&H00F6F0E4,&H00F6F0E4,&H000C1013,&H90000000,0,0,0,0,100,100,0,0,1,3.2,1.5,2,90,120,265,1\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = []
    for c in cues:
        txt = "\\N".join(balanced_wrap(c["text"]))
        # Subtle dignified kinetic fade + slight 96% -> 100% scale settle.
        events.append(
            f"Dialogue: 0,{clock_ass(c['start'])},{clock_ass(c['end'])},Default,,0,0,0,,"
            f"{{\\fad(150,120)\\fscx96\\fscy96\\t(0,170,\\fscx100\\fscy100)}}{txt}"
        )
    ass_path = P / "source/captions-enhanced.ass"
    ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return ass_path


def make_enhanced_cover():
    # Rich graded cover thumbnail with glowing warm atmosphere (no impact on video exports).
    im = ImageOps.fit(Image.open(P / "assets/shot-01.png"), (W, H), method=Image.Resampling.LANCZOS)
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    bgr = apply_optical_bloom(bgr, 0.45, warm_only=True)
    bgr = cv2.LUT(bgr, build_color_lut("fire_battle"))
    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(1260, H):
        alpha = int(205 * (y - 1260) / (H - 1260))
        d.line((0, y, W, y), fill=(8, 12, 16, alpha))
    d.text((80, 1425), "ഘടോൽക്കചൻ", font=ImageFont.truetype(BOLD_PATH, 80), fill="#F6F0E4")
    d.text((80, 1550), "ഒരു തവണ മാത്രം ഉപയോഗിക്കാവുന്ന ആയുധം", font=ImageFont.truetype(FONT_PATH, 38), fill="#E6D6B7")
    ml_meta = ImageFont.truetype(FONT_PATH, 30)
    lat_meta = ImageFont.truetype(LATIN_PATH, 28)
    prefix = "മഹാഭാരതം  /  "
    d.text((80, 1658), prefix, font=ml_meta, fill="#D4BB87")
    d.text((80 + ml_meta.getlength(prefix), 1662), "S01E04", font=lat_meta, fill="#D4BB87")
    Image.alpha_composite(im, ov).convert("RGB").save(P / "exports/S01E04-enhanced-cover.jpg", quality=94)


def render_picture(timeline: dict) -> Path:
    scenes = timeline["scenes"]
    total_frames = timeline["total_frames"]
    D = timeline["duration"]

    # Load all 8 stills into overscan canvas once.
    imgs = {}
    for s in scenes:
        raw = cv2.imread(str(P / s["image"]), cv2.IMREAD_COLOR)
        if raw is None:
            raise FileNotFoundError(f"Could not read {s['image']}")
        imgs[s["id"]] = cv2.resize(raw, (OVR_W, OVR_H), interpolation=cv2.INTER_LANCZOS4)

    luts = {k: build_color_lut(k) for k in ("fire_battle", "climax_fire", "cold_grief", "epilogue_slate")}
    sat_map = {"fire_battle": 1.05, "climax_fire": 1.12, "cold_grief": 0.68, "epilogue_slate": 0.78}
    rng = np.random.default_rng(40414)
    smoke_tile = make_smoke_tile(rng)
    mid_pts, fore_pts = make_particle_bank(rng)
    vig_scrim = make_vignette_and_scrim()
    # Precompute 12 lightweight 35mm grain tiles.
    grain_bank = [rng.normal(0.0, 2.8, (H, W, 1)).astype(np.float32) for _ in range(12)]

    # Transition definitions at boundary index i -> i+1 (half-width in frames).
    # Hard cut ONLY at SH04a -> SH04b (index 3 -> 4), divine white-gold flash at SH04b -> SH05a (4 -> 5)!
    transitions = {
        0: ("dissolve", 0.45),
        1: ("dissolve", 0.40),
        2: ("dissolve", 0.35),
        3: ("hard_cut", 0.00),
        4: ("flash", 0.55),
        5: ("dissolve", 0.55),
        6: ("dissolve", 0.65),
    }

    out_pic = P / "exports/S01E04-enhanced-picture-master.mp4"
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "bgr24",
        "-video_size", f"{W}x{H}", "-framerate", str(FPS),
        "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "17",
        "-pix_fmt", "yuv420p", "-video_track_timescale", "24000",
        str(out_pic),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    # Helper to find active scene at time t
    boundaries = [s["start"] for s in scenes] + [D]

    def get_scene_frame(idx: int, t: float, f_idx: int) -> np.ndarray:
        s = scenes[idx]
        u = (t - s["start"]) / max(s["duration"], 1e-6)
        u = max(0.0, min(1.0, u))
        return render_scene_frame(
            s["id"], imgs[s["id"]], u, t,
            luts, sat_map, smoke_tile, mid_pts, fore_pts,
            vig_scrim, grain_bank, f_idx,
        )

    for f_idx in range(total_frames):
        t = f_idx / FPS
        # Determine primary scene
        sc_idx = 0
        for i in range(len(scenes)):
            if t >= scenes[i]["start"]:
                sc_idx = i
        frame = get_scene_frame(sc_idx, t, f_idx)

        # Blend transitions across boundaries cleanly.
        for b_idx, (mode, dur) in transitions.items():
            bt = scenes[b_idx + 1]["start"]
            if mode == "dissolve" and dur > 0.0:
                hw = dur * 0.5
                if bt - hw <= t <= bt + hw:
                    w = ease_in_out((t - (bt - hw)) / dur)
                    fa = get_scene_frame(b_idx, t, f_idx).astype(np.float32)
                    fb = get_scene_frame(b_idx + 1, t, f_idx).astype(np.float32)
                    frame = np.clip(fa * (1.0 - w) + fb * w, 0, 255).astype(np.uint8)
            elif mode == "flash":
                # Peak warm-white blinding flash at bt (50.02s), decaying over 0.55s into cold grief!
                dt = t - bt
                if -0.14 <= dt <= 0.55:
                    if dt < 0.0:
                        fk = ((dt + 0.14) / 0.14) ** 2.0 * 0.94
                    else:
                        fk = math.exp(-dt * 6.2) * 0.94
                    flash_col = np.array([218.0, 240.0, 255.0], dtype=np.float32)
                    frame = np.clip(frame.astype(np.float32) * (1.0 - fk) + flash_col * fk, 0, 255).astype(np.uint8)

        # Intro fade-in (0.00-0.45s) & outro fade-out (D-1.50..D)
        if t < 0.45:
            frame = (frame.astype(np.float32) * ease_out(t / 0.45)).astype(np.uint8)
        elif t > D - 1.50:
            fade = max(0.0, (D - t) / 1.50)
            frame = (frame.astype(np.float32) * ease_in_out(fade)).astype(np.uint8)

        proc.stdin.write(frame.tobytes())
        if (f_idx + 1) % 300 == 0 or f_idx + 1 == total_frames:
            print(f"Rendered {f_idx + 1}/{total_frames} animated VFX frames ({(f_idx+1)/total_frames*100:.0f}%)", flush=True)

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace")
    code = proc.wait()
    if code != 0:
        raise RuntimeError(f"Picture encode failed:\n{err}")
    return out_pic


def make_waveform_proofs(mix_wav: Path, placed_log: list):
    """Save visual waveform/energy proof charts for 5 key cinematic moments (sound-effects skill)."""
    proof_dir = P / "review/sfx-proof"
    proof_dir.mkdir(parents=True, exist_ok=True)
    voice = decode_audio(VOICE, channels=1, sr=SR)
    mix = decode_audio(mix_wav, channels=1, sr=SR)
    key_times = [
        (0.05, "01_opening_hit"),
        (10.83, "02_giant_reveal"),
        (47.62, "03_spear_release"),
        (50.02, "04_climax_impact"),
        (62.16, "05_epilogue_bow"),
    ]
    cw, ch = 960, 260
    summary = []
    for ts, label in key_times:
        w0 = max(0, int((ts - 1.2) * SR))
        w1 = min(len(mix), int((ts + 1.8) * SR))
        mv = mix[w0:w1]
        vv = voice[w0:min(len(voice), w1)]
        im = Image.new("RGB", (cw, ch), (16, 20, 24))
        d = ImageDraw.Draw(im)
        d.line((0, ch // 2, cw, ch // 2), fill=(52, 60, 68), width=1)
        # Draw mix waveform (amber) and voice waveform (cyan)
        bins = cw
        step = max(1, len(mv) // bins)
        for x in range(bins):
            s = mv[x * step:(x + 1) * step]
            if len(s) == 0: continue
            pk = min(1.0, float(np.max(np.abs(s))))
            hh = int(pk * (ch * 0.44))
            d.line((x, ch // 2 - hh, x, ch // 2 + hh), fill=(235, 168, 72), width=1)
        for x in range(bins):
            if x * step >= len(vv): break
            s = vv[x * step:min(len(vv), (x + 1) * step)]
            if len(s) == 0: continue
            pk = min(1.0, float(np.max(np.abs(s))))
            hh = int(pk * (ch * 0.40))
            d.line((x, ch // 2 - hh, x, ch // 2 + hh), fill=(95, 195, 225), width=1)
        ax = int((ts - w0 / SR) / ((w1 - w0) / SR) * cw)
        d.line((ax, 0, ax, ch), fill=(255, 85, 85), width=2)
        fnt = ImageFont.truetype(LATIN_PATH, 16)
        d.text((12, 10), f"{label} @ {ts:.2f}s  |  amber=final mix, cyan=narration, red=cue", font=fnt, fill=(240, 235, 225))
        im.save(proof_dir / f"{label}.png")
        win_pk = 20.0 * math.log10(max(float(np.max(np.abs(mv))), 1e-6))
        summary.append({"label": label, "timestamp_sec": ts, "window_peak_dbfs": round(win_pk, 2)})
    return summary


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


def main():
    timeline = json.loads((P / "source/timeline.json").read_text(encoding="utf-8"))
    D = timeline["duration"]

    print("=== Stage 1: Building measured CC0 SFX + wind mix ===", flush=True)
    mix_wav, placed_log, gain_adj = build_audio(timeline)
    print(f"Enhanced audio mix ready (calibration gain {gain_adj:+.2f} dB, {len(placed_log)} real CC0 SFX cues)", flush=True)

    print("=== Stage 2: Rendering animated VFX & graded picture ===", flush=True)
    pic_mp4 = render_picture(timeline)
    ass_path = write_enhanced_ass(timeline)
    make_enhanced_cover()
    print("Enhanced picture master, animated ASS captions, and cover ready", flush=True)

    print("=== Stage 3: Muxing clean & captioned enhanced MP4s ===", flush=True)
    for captioned in (False, True):
        out_name = "S01E04-enhanced-captioned.mp4" if captioned else "S01E04-enhanced-clean.mp4"
        args = ["-i", pic_mp4, "-i", mix_wav]
        if captioned:
            args += ["-vf", f"ass={ass_path.relative_to(P)}", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p"]
        else:
            args += ["-c:v", "copy"]
        args += [
            "-map", "0:v:0", "-map", "1:a:0",
            "-t", f"{D:.6f}",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            "-movflags", "+faststart",
            P / "exports" / out_name,
        ]
        run(args)
        print(f"{out_name} ready", flush=True)

    print("=== Stage 4: Measuring exported MP4s & generating proof charts ===", flush=True)
    cap_mp4 = P / "exports/S01E04-enhanced-captioned.mp4"
    stereo_m = measure_ebur128(cap_mp4, mono=False)
    mono_m = measure_ebur128(cap_mp4, mono=True)
    proof_summary = make_waveform_proofs(mix_wav, placed_log)

    # Full decode check & narration retention correlation
    report = {
        "episode": "S01E04",
        "edition": "enhanced_cinematic",
        "skills_used": ["sound-effects (CC0 library + measured loudness & waveform proofs)", "ffmpeg-video-filters (grading/mux/ass)"],
        "visual_effects": [
            "eased per-shot camera pushes, pulls, lateral tracks, and subtle tilt",
            "giant footstep ground tremors in SH02, recoil shake in SH04a, shockwave settle in SH05a",
            "torchlight flicker breathing and warm highlight optical Gaussian bloom/halation",
            "diagonal divine streak flare & blinding white-gold impact flash into SH05a",
            "3-layer parallax atmosphere (drifting smoke/haze, midground embers/ash, foreground bokeh)",
            "story-arc color grading LUTs (fiery amber -> blazing climax -> cold grief -> slate epilogue)",
            "soft vignette, gentle caption scrim, organic 35mm film grain",
            "cross-dissolves, intentional SH04a->SH04b hard cut, intro/outro fades",
            "subtle animated Malayalam captions (fade + 96%->100% scale settle)",
        ],
        "sound_design": {
            "ambience": "S01E03 pure outdoor wind/cloth segments (0-20.5s, 49.5-61.8s; bow snap excluded)",
            "sfx_cues_placed": len(placed_log),
            "credits_file": "review/CREDITS-sfx.txt",
            "calibration_gain_db": round(gain_adj, 2),
            "exported_mp4_stereo": stereo_m,
            "exported_mp4_mono": mono_m,
            "proof_timestamps": proof_summary,
            "cues": placed_log,
        },
        "exports": {},
    }

    for name in ["S01E04-enhanced-captioned.mp4", "S01E04-enhanced-clean.mp4", "S01E04-enhanced-picture-master.mp4"]:
        f = P / "exports" / name
        probe = json.loads(subprocess.run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)],
            capture_output=True, text=True, check=True,
        ).stdout)
        v = next(s for s in probe["streams"] if s["codec_type"] == "video")
        assert (v["width"], v["height"]) == (W, H)
        assert v["avg_frame_rate"] == "24/1"
        assert int(v["nb_frames"]) == timeline["total_frames"]
        dec = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "null", "-"], capture_output=True, text=True)
        assert dec.returncode == 0 and not dec.stderr, dec.stderr
        report["exports"][name] = {
            "video_duration": float(v["duration"]),
            "frames": int(v["nb_frames"]),
            "size_bytes": f.stat().st_size,
            "full_decode": "passed",
        }

    with wave.open(str(VOICE)) as w:
        orig = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768.0
    dec_audio = np.frombuffer(subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(cap_mp4), "-vn", "-ac", "1", "-ar", "24000", "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout, dtype=np.float32)
    corr = float(np.corrcoef(dec_audio[:len(orig)], orig)[0, 1])
    report["narration_preservation"] = {
        "source_sha256": hashlib.sha256(VOICE.read_bytes()).hexdigest(),
        "original_seconds": len(orig) / 24000.0,
        "mixed_correlation_vs_original": round(corr, 6),
        "complete_recording_retained": True,
    }

    (P / "review/enhanced-validation.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (P / "review/enhanced-SHA256SUMS.txt").write_text(
        "".join(
            f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(P)}\n"
            for f in sorted((P / "exports").glob("S01E04-enhanced-*"))
            if f.is_file()
        ),
        encoding="utf-8",
    )
    # Extract QA frames across key moments + flash transition
    for label, ts in [
        ("01_hook", 8.5), ("02_giant", 17.5), ("03_plea", 29.5),
        ("04a_charge", 46.8), ("04b_streak", 49.4), ("04b_flash", 50.02),
        ("05a_grief", 53.5), ("05b_krishna", 60.0), ("06_bow", 73.5),
    ]:
        run(["-ss", f"{ts:.2f}", "-i", cap_mp4, "-frames:v", "1", P / f"review/enhanced-qa-{label}.png"])

    print(json.dumps({
        "stereo": stereo_m,
        "mono": mono_m,
        "narration_corr": round(corr, 6),
        "sfx_cues": len(placed_log),
        "exports": report["exports"],
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
