# S01E04 — Ghatotkacha (`ep4-antigrvity`)

Simple-cut Episode 4 delivery built strictly inside `seasons/season-01/episodes/episode-04/ep4-antigrvity/`.

## Enhanced edition (latest user request — overrides Episode 4 exception)

The user explicitly overrode the earlier S01E04 simple-cut exception and asked for full sound effects, effects, filters, animation, and installed skills. The v1 simple-cut files and original WAV remain untouched alongside these enhanced exports.

### Enhanced deliverables
- `exports/S01E04-enhanced-captioned.mp4` — **Main upload file**: `1080×1920`, `24 fps`, `1823` frames, `75.958 s`, H.264 (`crf=22`, `tune=film`, `maxrate=7M`) + AAC 48 kHz 192 kbps, **`39 MiB`** (includes series branding overlay `കഥാനേരം | S01 / E04 | gold rule | ഘടോൽക്കചൻ` **and** burned-in animated Malayalam captions)
- `exports/S01E04-enhanced-clean.mp4` — Branded no-subtitle variant (`39 MiB`, same SFX/wind mix, VFX, and `branding-overlay.png`)
- `exports/S01E04-enhanced-picture-master.mp4` — high-bitrate silent VFX picture master (`327 MiB`)
- `exports/S01E04-enhanced-cover.jpg` — series-matched cover thumbnail (`510 KiB`: `കഥാനേരം`, `ഘടോൽക്കചൻ`, gold rule, hook, `മഹാഭാരതം / 04`)
- `assets/branding-overlay.png` — series header/watermark overlay matching `S01E02`/`S01E03`
- `audio/S01E04-enhanced-mix.wav`, `audio/S01E04-sfx-stem.wav`, `audio/S01E04-wind-bed.wav` — separated audio stems

### Skills & pipeline used
- **`sound-effects` skill** (`~/.gemini/config/skills/sound-effects`): 20 placed real CC0 SFX cues (Freesound & Kenney, logged in `source/sfx-cues.json` and `review/CREDITS-sfx.txt`), onset/peak/end alignment, loudness & true-peak check on the exported MP4, and waveform proof charts in `review/sfx-proof/`.
- **`ffmpeg-video-filters` skill** (`~/.gemini/config/skills/ffmpeg-video-filters`): filtering, subtitle burn-in, fading, and final H.264/AAC encoding.
- **OpenCV / NumPy / SciPy / Pillow** (`source/build_enhanced.py`):
  - Per-shot eased camera choreography (push-in, pull-back, lateral track, slight dynamic tilt, handheld micro-drift)
  - Footstep ground tremors in SH02 (`10.85s`, `18.20s`, `20.20s`), power recoil shake in SH04a, shockwave settle in SH05a
  - Torchlight flicker breathing and highlight-keyed optical Gaussian bloom/halation
  - Diagonal Vasavi Shakti flare buildup in SH04b and blinding warm-white divine flash peaking right at `50.02s`
  - 3-layer parallax atmosphere (drifting volumetric smoke, rising fire embers shifting to falling grey ash after SH05a, foreground bokeh specks)
  - Story-arc color grading LUTs (`fire_battle` → `climax_fire` → desaturated `cold_grief` → `epilogue_slate`), soft vignette, subtle lower caption scrim, organic 35mm film grain
  - Cross-dissolves, intentional SH04a→SH04b hard cut, intro/outro fades, and subtle animated Malayalam captions (`\fad(150,120)` + `96%→100%` settle)

### Measured audio & 5 headphone-check timestamps
- Exported MP4 (stereo & mono): **`-16.3 LUFS` integrated**, **`LRA 3.7 LU`**, **`-3.7 dBFS` true peak** (source narration retained; lag-compensated first-10s correlation `0.8155` at `5.96 ms` limiter/highpass latency).
- Ambient wind bed: S01E03 pure outdoor wind/cloth segments (`0–20.5 s` and `49.5–61.8 s`; bow snap excluded), ducked under speech.
- Recommended timestamps to check with headphones:
  1. `00:00.05` — opening dramatic hit under narration start
  2. `00:10.83` — sweeping transition + low sub-bass giant reveal (SH01 → SH02)
  3. `00:47.62` — rising charge swell peaking on hard-cut spear release whip (SH04a → SH04b)
  4. `00:50.02` — final riser + blinding strike boom in the silence gap before `ഘടോൽക്കചൻ വീണു.`
  5. `01:02.16` — mournful epilogue resonance entering the final bow shot (SH05b → SH06)

### Rebuild enhanced edition
```bash
python3 source/build_enhanced.py
```

---

## Episode 4 simple-cut archive (v1)

Per `AGENTS.md`:
> For S01E04 only, use the user's narration and Malayalam captions with simple cuts. Skip added effects, background music, sound-effect beds, cinematic filters and decorative animation this time.

- **Audio:** Original supplied narration preserved unmodified (`../Generated Audio December 31, 2026 - 11_20AM.wav`, `75.920 s`, SHA-256 `63868e1487bb04856a5ca720ef1a19e5e0059a0eebf3f8e9e7b7e1025be8ed07`), only padded by ~0.038 s of silence (`apad`) to reach an exact 24 fps frame count (`1823` frames, `75.958333 s`).
- **Music / SFX / effects / grading / animation:** None (`effects_applied: []`, `music_applied: false`, `sfx_applied: false`, `grading_applied: false`, `decorative_animation: false`).
- **Transitions:** Hard cuts only between 8 static `1080×1920` stills (scaled from native `756×1344` 9:16 assets).
- **Captions:** Static, un-animated `Noto Sans Malayalam` (no `\fad`, no karaoke, no overlays or dark gradient bars on video exports), matching the actual spoken narration (`AUDIO_TAGGED.txt`, including `കൗരവവീരന്മാർ` in SH03 rather than the older `CAPTIONS.md` draft `ദുര്യോധനൻ`).

## Deliverables

- `exports/S01E04-captioned.mp4` — `1080×1920`, `24 fps`, H.264 + AAC 48 kHz 192 kbps, burned-in Malayalam captions (`8.58 MB`)
- `exports/S01E04-clean.mp4` — same picture master and narration without burned-in captions (`7.75 MB`)
- `exports/S01E04-picture-master.mp4` — silent video-only hard-cut picture master (`6.18 MB`)
- `exports/S01E04-captions-ml.srt` — 29-cue Malayalam SRT
- `exports/S01E04-captions-ml.vtt` — 29-cue Malayalam WebVTT
- `exports/S01E04-cover.jpg` — static episode cover thumbnail (`മഹാഭാരതം / S01E04`)

## Timing & source files

- `source/scene-starts.json` — 8 hard-cut shot timestamps aligned to waveform pauses
- `source/phrase-timing.json` — 29 phrase-level Malayalam caption cues
- `source/timeline.json` — generated frame-exact timeline and compliance metadata
- `source/captions.json` / `source/captions.ass` — generated caption data and ASS subtitle file
- `source/image-prompts.json` — selected assets, native resolutions, reference sheets, and review notes
- `source/build_episode.py` — reproducible Python/FFmpeg/Pillow build script
- `source/validate_delivery.py` — technical and audio-correlation validator
- `review/validation.json` / `review/SHA256SUMS.txt` — validation output and export checksums
- `review/qa-*.png` — extracted frame checks from `S01E04-captioned.mp4`

**Caption alignment note:** Phrase boundaries were mapped using waveform silence detection (`silencedetect`), RMS energy checks, and listening to overlapping audio chunks. This is manually inspected phrase-level mapping, not certified word-level forced alignment.

## Continuity notes

- Karna appears in his post-donation state (no natural divine golden `kavacha`, no divine earrings) with exactly one Vasavi Shakti spear.
- `shot-02.png` uses generation v1 (v2 was rejected because it merged Bhima's and Ghatotkacha's maces).
- `shot-05b.png` uses generation v2 (quieter spent-light trail; battlefield charioteer Krishna without flute, peacock feather, or smile).
- All scene visuals are creative AI-generated mythic illustrations, non-graphic, with no text/logos/watermarks. This package does not alter or remove any platform AI-generated-content labels.

## Rebuild & validate

```bash
python3 source/build_episode.py && python3 source/validate_delivery.py
```
