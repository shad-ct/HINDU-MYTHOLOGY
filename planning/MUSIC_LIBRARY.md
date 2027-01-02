# കഥാനേരം — Approved Epic Background Music Library

> **Explicit user approval (2027-01-01):** Only **soothing, epic, mythological-appropriate** tracks are approved for background scoring. White/pink/brown-noise ambient beds, wind-only loops, modern electronic beats, and disrespectful/out-of-tone tracks are **strictly forbidden**.

All audio binaries live locally in gitignored `audio-library/music/` (`masters/` and `cues/`) — **never commit `.mp3` or `.wav` files to Git**. Machine-readable catalog: [music_library.json](music_library.json).

## Verified License (checked 2027-01-01)
- **Provider:** Mixkit (`https://mixkit.co/license/#musicFree`) — **Mixkit Stock Music Free License**
- **Allowed:** YouTube (including monetized), Instagram, TikTok, social media videos, podcasts, online ads, education. No credit required (still logged in `CREDITS-audio.txt` per episode for provenance).
- **Not allowed:** CDs/DVDs, TV/radio broadcast, video games, music-only remixes/releases, Content ID / rights-management registration, or standalone redistribution.

## Approved Source Tracks (4 tracks)

| Mixkit ID | Title | Artist | Duration | Local Master (gitignored) | Style |
| --- | --- | --- | --- | --- | --- |
| `#21` | *Indian Meditations* | Ahjay Stelino | `168.0 s` | `audio-library/music/masters/mixkit-21.mp3` | Traditional bansuri flute, tanpura drone, gentle sitar |
| `#127` | *Valley Sunset* | Alejandro Magaña (A. M.) | `133.8 s` | `audio-library/music/masters/mixkit-127.mp3` | Warm atmospheric harmonic pads (no hiss) |
| `#587` | *Discover* | Eugenio Mininni | `144.0 s` | `audio-library/music/masters/mixkit-587.mp3` | Noble orchestral cello, sweeping strings & soft piano |
| `#614` | *Silent Descent* | Eugenio Mininni | `160.4 s` | `audio-library/music/masters/mixkit-614.mp3` | Intimate solo piano & poignant bowed strings |

## Rejected / Forbidden Tracks & Sounds
- **Synthetic white/pink/brown-noise beds** (e.g., S02E01 `synthesize_forest_ambience()`, wind/leaf-rustle/air generators) — **never use.**
- **Looped wind-only ambience WAVs** (e.g., S01E03 `music-61.8s-89e5a9534e38.wav`) — **never use.**
- **Mixkit `#184` (*Vastness*)** — modern electronic beat/hi-hat; unsuitable for epic Hindu mythology.
- **Mixkit `#205` (*India*)** — noisy percussion, high spectral flatness (`0.1184`, HF `6.7%`).
- **Mixkit `#525` (*Spiritual Moment*)** — excluded by user during audition review.

## Labeled Situational Cues (12 ready-to-crossfade WAVs)

All cues are cut at musical phrase boundaries (`48 kHz` stereo PCM, gentle `1.0 s` fade-in / `1.5 s` fade-out) and live in `audio-library/music/cues/<id>.wav`.

| Cue ID | Source | Cut (`s`) | Len | Musical Texture | Best Story Situations |
| --- | --- | --- | --- | --- | --- |
| `sacred_flute_opening` | `#21` | `0.0–55.0` | `55.0 s` | Serene tanpura + bansuri flute | Ashram/Himalayan dawn, sage wisdom, Narada, sacred calm |
| `indian_flute_sitar_warm` | `#21` | `55.0–99.0` | `44.0 s` | Warm bansuri + gentle sitar plucks | Journey, banyan tree shade, Vishnu in disguise, curiosity |
| `indian_flute_resolution` | `#21` | `99.0–168.0` | `69.0 s` | Reflective bansuri + tanpura resolve | Emotional payoff, divine grace, relief, gratitude, calm ending |
| `mist_sunset_intro` | `#127` | `0.0–35.0` | `35.0 s` | Soft airy harmonic pad shimmer | Misty twilight opening, gentle transition, serene atmosphere |
| `deep_penance_horizon` | `#127` | `35.0–95.0` | `60.0 s` | Vast warm sustained harmonic swell | Austere penance, suspenseful stillness, looming threat, Halahala teaser |
| `quiet_aftermath_fade` | `#127` | `95.0–133.8` | `38.8 s` | Receding soothing ambient chords | Threat dissolving offscreen, peaceful empty path, hushed silence |
| `epic_strings_setup` | `#587` | `0.0–55.0` | `55.0 s` | Noble cello/strings + gentle piano | Mythic premise, solemn vow, boon granted, rising stakes |
| `epic_orchestral_climax` | `#587` | `55.0–100.0` | `45.0 s` | Sweeping orchestral strings + piano | Epic pursuit, cosmic chase, divine revelation, awe & wonder |
| `epic_piano_strings_outro` | `#587` | `100.0–144.0` | `44.0 s` | Descending strings → soft piano | Dignified ending, moral summary, smooth bridge to next part |
| `solemn_piano_dilemma` | `#614` | `0.0–42.0` | `42.0 s` | Intimate fragile solo piano | Inner conflict, subtle question, seed of doubt, realization |
| `emotional_strings_weight` | `#614` | `42.0–125.0` | `83.0 s` | Moving bowed strings over piano | Burden of promise, pride turning to peril, grief, sacrifice |
| `hushed_piano_epilogue` | `#614` | `125.0–160.4` | `35.4 s` | Sparse haunting solo piano fade | Stillness before turning point, solemn aftermath, eerie epilogue |

## How to Assemble a Scene-Scored Music Bed per Episode/Part
1. Map each scene/act of the measured narration WAV to the matching labeled cue above (`2.0–2.5 s` equal-power cosine crossfades between cues — **never abrupt cuts**).
2. Normalize each cue cleanly before crossfading so emotional transitions feel seamless and soothing (never sudden volume jumps).
3. Apply vocal-clarity EQ to the assembled music stem: `highpass=f=60,equalizer=f=2400:width_type=q:width=1.0:g=-3.5,lowpass=f=10500`, normalized to **`-35.0 LUFS`** (`-34` to `-36 LUFS`).
4. Sidechain-duck under narration: `sidechaincompress=threshold=0.025:ratio=6:attack=15:release=380` (gentle swells only inside pauses/intros/outros).
5. Optional sparse CC0 one-shot SFX in measured breath pauses only (never continuous hiss/wind beds).
6. Master to stereo `48 kHz`, **`-16.0 LUFS` integrated, true peak `≤ -2.0 dBFS`** (verified stereo + mono-fold), voice-over-music separation **`≥ 16 dB`** pre-duck during active speech.
7. Log exact cue timestamps & Mixkit source credits in each episode's `review/CREDITS-sfx.txt` (and `source/music-plan.json`).
