# S02E02 Background Music Audition Samples (No White Noise)

Generated 2027-01-01 for user audition **before** launching S02E02 Part A / B / C video builds.

## Verified License Check (checked 2027-01-01)
- **Source:** Mixkit (`https://mixkit.co/license/#musicFree`) — **Mixkit Stock Music Free License**
- **Allowed:** YouTube (incl. monetized), Instagram, TikTok, social media videos, podcasts, online ads, education. No credit required.
- **Not allowed:** CDs/DVDs, TV/radio broadcast, video games, remixing into a music-only release, Content ID / rights-management registration, or standalone redistribution (files live in gitignored `ep2-build/` cache, never committed).

## Samples Ready to Play

| # | Track & Artist | Mixkit ID | Mixed w/ `S02E02-A` voice (`34.6 s`) | Music-only (`30 s`) | Loudness (mixed) | Voice-over-music (pre-duck) | Spectral flatness (lower = more melodic) | HF `>4.5 kHz` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | *Indian Meditations* (flute/tanpura opening) — Ahjay Stelino | `#21` (`168.0 s`) | `sample-1-indian-meditations-flute-with-s02e02a-voice.mp3` | `sample-1-indian-meditations-flute-music-only-30s.mp3` | `-16.2 LUFS` / `-2.3 dBFS` TP | `17.5 dB` (+ ducking) | `0.0015` | `0.4%` |
| 2 | *Indian Meditations* (bansuri + sitar/tabla section) — Ahjay Stelino | `#21` (`@58 s`) | `sample-2-indian-meditations-sitar-tabla-with-s02e02a-voice.mp3` | `sample-2-indian-meditations-sitar-tabla-music-only-30s.mp3` | `-16.2 LUFS` / `-2.3 dBFS` TP | `18.5 dB` (+ ducking) | `0.0015` | `0.4%` |
| 3 | *Discover* (warm orchestral strings & piano) — Eugenio Mininni | `#587` (`144.0 s`) | `sample-3-cinematic-strings-piano-with-s02e02a-voice.mp3` | `sample-3-cinematic-strings-piano-music-only-30s.mp3` | `-16.2 LUFS` / `-2.4 dBFS` TP | `16.1 dB` (+ ducking) | `0.0004` | `0.0%` |

*(For reference, `#205 India` was rejected during screening because its spectral flatness was `0.1184` and HF energy `6.7%`.)*

## Mix Chain Used (POST_PRODUCTION_STANDARD.md §4)
- Music stem: `HPF 60 Hz`, `-3.5 dB` EQ dip at `2.4 kHz` (`Q=1.0`), `LPF 10.5 kHz`, normalized to `-35.0 LUFS` pre-duck.
- Sidechain ducking under narration: `threshold=0.025:ratio=6:attack=15:release=380`.
- Two-pass loudness master: stereo `48 kHz`, `-16.0 LUFS` target, `TP ≤ -2.0 dBFS`.
- Narration files verified (raw PCM 24 kHz mono 16-bit, note header `byterate=96000` quirk):
  - `S02E02-A`: `165.71 s`
  - `S02E02-B`: `156.70 s`
  - `S02E02-C`: `169.23 s`
