## Historical exception: S01E04 v1

For the original S01E04 v1 cut only, the user asked to skip effects, background music and video filters (simple cuts, narration and captions). The user explicitly reconfirmed full effects for **S01E05 and future videos** ("i need effects bro you may like update the docs too"). On **2027-01-01 (before S02E02)**, the user explicitly directed replacing annoying white-noise-like background ambience beds with **quiet, melodic, story-matched background music** lowered beneath narration.

# Effects, animation, branding and audio standard

Explicit user preference: apply visual/branding effects to **S01E03, S01E05, and all future videos** by default, and apply the **quiet melodic background music standard (Section 4 — NO white/pink/brown-noise ambient beds)** to **S02E02 and all future videos**. Episodes `S01E01`–`S02E01` and the existing trailer stay as delivered unless separately requested.

## 1. Signature branding overlay (mandatory — match S01E03 / S01E04)

Do **not** use ad-hoc corner watermarks or render Latin episode codes inside a Malayalam-only font (which produces missing-glyph boxes `□`). Every branded export (`clean` and `captioned`) uses the transparent `1080×1920` `assets/branding-overlay.png` layout established in S01E03 and S01E04:

- **Scrims:** Top dark gradient (`(13, 20, 20)`, fading from alpha ~`110–165` at `y=0` to `0` by `y=260–270`; use the richer `165` alpha + soft Gaussian drop shadow for bright daytime/golden skies). Bottom dark gradient fading smoothly from `0` at `y=1180–1220` to alpha ~`150–195` at `y=1919`.
- **Top-left `(70, 65)`:** `കഥാനേരം` in `NotoSansMalayalam-Bold.ttf`, size `36`, color `#EEE5D6`.
- **Top-right `(990, 80)`, `anchor="ra"`:** `S01 / E05` (matching season/episode ID) in **`DejaVuSans.ttf`** (Latin-capable font — never `NotoSansMalayalam`), size `22`, color `#D1B37C`.
- **Header hairline:** `(72, 142)` to `(990, 142)`, `(184, 148, 80, 160–170)`, width `2`.
- **Bottom-center `(540, 1780)`, `anchor="mm"`:** Malayalam episode title (e.g. `ദ്രോണാചാര്യർ`) in `NotoSansMalayalam-Regular.ttf`, size `27`, color `#CDB88D`.
- **Fade sync:** Fade the branding overlay cleanly in (`0.0–0.55 s`) and out (`D−1.50..D`) in sync with the picture fades.
- Keep `picture-master.mp4` unbranded and uncaptioned.

## 2. Animation, character motion and visual effects

Start from the actual user recording and the approved story wording. Avoid flat static stills or plain uniform Ken Burns zooms alone:

- **Localized character & environmental motion (`cv2.remap` smooth C¹ Gaussian/cosine warp fields):** Add restrained, artifact-free motion matched to each shot's landmarks — chest/shoulder breathing matched to emotion (tense, bellowing shout, heavy sigh, shuddering grief, calm stillness), subtle head tilts/nods/recoils, hand tremor or gestures, loosening weapon grip, striding gait bob, billowing capes/shawls/hair/canopy tassels, waving battle flags, background animals/horses/elephants, and scene-matched specular details (glistening tears, lowered-blade glint, flickering camp lamp flame). Pre-verify normalized coordinates on a grid sheet; never warp anatomy uncannily.
- **Camera choreography:** Varied purposeful pushes, pulls, lateral drifts, slight story tilts, and damped micro-tremors synced to real impacts/footsteps (near-stillness during solemn surrender scenes).
- **Atmospheric VFX:** Layer story-accurate elements only — drifting golden dust haze, volumetric sun shafts, rolling twilight/night mist, 3-depth parallax dust/ash/ember particles, soft optical highlight bloom (warm-keyed on flames/sunlight), subtle vignette, and organic 35mm film grain. Rain, lightning, and thunder belong **only** in storm scenes.
- **Progressive color grading (LUTs):** Shift grade purposefully across the narrative arc (e.g., `golden_ochre` → `moral_split` → `cold_grief` → `still_amber` → `twilight_slate` → `epilogue_night`), preserving natural skin readability.

## 3. Visual transitions

Choose **story-motivated transitions** instead of uniform cuts:

- Golden dust-sweep cross-dissolve (wide battlefield reveals)
- Directional horizontal wind-haze whip dissolve (action/announcement shifts)
- Somber dip-through-shadow dissolve (moving from noisy action into moral stillness)
- Sharp emotional cut with subtle micro-vignette pulse (sudden realization/shock)
- Quiet long exhale dissolve (grief into calm resignation)
- Cool twilight mist dissolve (tension/approaching threat)
- Dignified fade-through-black (respectful off-screen passing / aftermath)

## 4. Audio, background music and SFX mastering (updated 2027-01-01 — S02E02 onward)

> [!IMPORTANT]
> **Explicit user directive (2027-01-01):** Replace continuous wind/hiss/"white-noise" ambience beds with **quiet, genuinely musical, story-matched background music** lowered clearly beneath the Malayalam narration. Never use synthetic filtered-noise beds in future episodes.

- **Preserve narration untouched:** Copy the user's original recording WAV byte-for-byte into `audio/recordings/`; never stretch, cut words, or overwrite. Keep narration recording **music-free** in Google AI Studio — music is mixed in post-production.
- **Forbidden background beds (do NOT use on S02E02+):**
  - **NO** synthetic white/pink/brown-noise generators (`rng.standard_normal`, lowpass/bandpass "breeze", "wind", "leaf rustle", or "shrine air" hiss — e.g. the superseded `synthesize_forest_ambience()` in `S02E01`).
  - **NO** continuous looped non-musical wind/cloth/dust ambience WAVs (e.g. `demos/S01E03/audio/effects/music-61.8s-89e5a9534e38.wav`) sitting under narration.
  - **NO** modern electronic beats, noisy percussion, or out-of-tone tracks rejected by the user (`#184 Vastness`, `#205 India`, `#525 Spiritual Moment`).
  - **NO** copyrighted film scores, recognizable devotional songs, or unlicensed recordings.
- **Approved epic background music library (mandatory default for S02E02+):**
  - Use the **user-approved 4-track Mixkit library** documented in [MUSIC_LIBRARY.md](MUSIC_LIBRARY.md) / [music_library.json](music_library.json) (Mixkit Stock Music Free License, verified `2027-01-01` — YouTube incl. monetized, Instagram, TikTok allowed; no Content ID registration or standalone redistribution; audio binaries stay in gitignored `audio-library/music/`):
    - **`#21` *Indian Meditations*** (Ahjay Stelino) — bansuri flute, tanpura, sitar (`sacred_flute_opening`, `indian_flute_sitar_warm`, `indian_flute_resolution`).
    - **`#127` *Valley Sunset*** (Alejandro Magaña (A. M.)) — warm harmonic pads (`mist_sunset_intro`, `deep_penance_horizon`, `quiet_aftermath_fade`).
    - **`#587` *Discover*** (Eugenio Mininni) — noble orchestral cello, strings & piano (`epic_strings_setup`, `epic_orchestral_climax`, `epic_piano_strings_outro`).
    - **`#614` *Silent Descent*** (Eugenio Mininni) — intimate piano & poignant bowed strings (`solemn_piano_dilemma`, `emotional_strings_weight`, `hushed_piano_epilogue`).
  - **Situational cue assembly (soothing & engaging):** Cut/select cues by exact story situation and join them with **`2.0–2.5 s` equal-power cosine crossfades** (never abrupt chops, never flat looping). Normalize cues consistently before crossfading so transitions feel seamless and soothing across the emotional arc. Log exact cue timeline & credits in `CREDITS-sfx.txt` and `source/music-plan.json`.
- **Music level & vocal-clarity EQ (keep narration clearly dominant):**
  - Pre-mix music bed **lower than earlier ambient beds**: normalize the instrumental music stem to **`-34.0` to `-36.0 LUFS`** integrated (roughly `16–20 dB` quieter than narration *before* ducking — noticeably softer than S02E01's `-26 dBFS` noise bed and gentler than S01E01's `-32 LUFS`).
  - Apply gentle vocal-clarity shaping to the music stem only: high-pass **`55–65 Hz`** (clean low end, zero rumble), gentle **`-3 dB` presence dip centered around `2.2–3.0 kHz`** (`Q ≈ 1.0`, carving room for Malayalam consonants), and soft low-pass **`10–12 kHz`** (no sizzle/hiss).
  - Fade music smoothly in (`0.8–1.2 s`) and out (`1.5–2.5 s`, synced with picture fade).
- **Sparse spot SFX cues (optional & restrained):** Keep only crisp, realistic, short CC0 one-shot SFX (bundled library from `sound-effects` skill, logged in `CREDITS-sfx.txt`) aligned to onset, peak, or end inside **measured breath pauses** (sacred bell, soft footstep, wood creak, subtle low impact, gentle chime). Avoid harsh broadband whooshes or continuous noisy layers under speech.
- **Sidechain-ducked mixing & loudness:** Build a **stereo `48 kHz` sidechain-ducked mix**:
  - Music bed ducked strongly under speech: `sidechaincompress=threshold=0.025:ratio=6:attack=15:release=380` (allowing soft ~`+4 to +6 dB` swells only inside natural pauses, intros, and outros).
  - Spot SFX ducked moderately (`threshold=0.032:ratio=2.5:attack=6:release=260`) only if overlapping speech edges.
  - Calibrate final stereo master to **`-16.0 LUFS` integrated** with **true peak `≤ -2.0 dBFS`** (verified via `ebur128` both stereo and mono-fold).
- **Anti-white-noise QA checks (mandatory before staging):**
  - Verify the music stem has low broadband noise/spectral flatness (confirming melodic/harmonic content, not static/hiss) and measure speech-to-music separation during spoken segments (target **≥ `16–18 dB`** voice-over-music advantage during active speech).
  - Generate waveform proof PNGs for 5 key cues in `review/sfx-proof/`.
  - Note honestly that automated tools cannot subjectively judge musical taste; invite the user to audition the exported MP4 before publishing.

## 5. Subtitles, cover and delivery package

- **Captions:** Verify text **verbatim** against `AUDIO_TAGGED.txt` (tags stripped). Export editable `.srt`, `.vtt`, and animated `.ass` (`Noto Sans Malayalam`, size `48`, warm ivory `#F6F0E4`, dark outline/shadow, `MarginV=265` clear above the `y=1780` footer title, balanced 2-line wrap, gentle fade + `96%→100%` scale settle). Note DTW/acoustic timing estimates honestly and recommend a listening check.
- **Cover thumbnail (`1080×1920` JPG):** Graded hero frame matching the signature header (`കഥാനേരം` + `S01 / EXX` with enough top scrim/shadow to stay crisp over bright skies), bold Malayalam title, episode question/subtitle, and `മഹാഭാരതം / S01EXX` metadata line.
- **Exports:** Save `picture-master.mp4` (unbranded/uncaptioned), `clean.mp4` (branded, no captions), `captioned.mp4` (branded + captions), `.srt`, `.vtt`, `cover.jpg`, `CREDITS-sfx.txt`, QA frames, contact sheet, validation JSON, and SHA-256 sums. Preserve earlier renders separately.
- **Finished-release staging (`finish/`):** Copy the latest finished captioned MP4 and cover thumbnail for each completed narrated episode into root `finish/` using lowercase names (`s01ep01.mp4`, `s01ep01-cover.jpg`, `s01ep02.mp4`, …) and keep the consolidated catalog `finish/README.md` updated with file details, titles, descriptions, and hashtags. Do not put silent previews (`S01E06`–`S01E12` batch previews) into `finish/`.
- **GitHub Releases archival & local cleanup:** After staging and verifying an episode, upload its complete media archive (`sXXepYY-media.tar`) and standalone `finish/` copies to a GitHub Release via `python3 tools/archive_to_github.py upload --tag sXXepYY`, confirm `python3 tools/archive_to_github.py audit` passes, and commit/push metadata + `planning/GITHUB_STORAGE*` to `main`. Never commit heavy `.mp4`/`.wav`/`.zip`/episode image binaries to `.git/`. Only prune older completed episodes locally after verified remote upload (using `tools/archive_to_github.py prune`), always keeping `characters/`, all text/code/captions/manifests, WIP unrecorded episodes, and the latest completed episode locally. See `planning/GITHUB_STORAGE.md`.

Generated artwork remains generated artwork after editing. Do not guarantee that filters, animation or metadata changes will prevent a platform label. No label-stripping or disclosure-bypass workflow is part of this standard.

## S01E03 treatment *(historical — audio bed superseded for S02E02+)*

Use independently moving dusty foreground particles, soft wind haze and changing daylight over the Kurukshetra stills, varied slow camera pushes/drifts, soft transitions and restrained warm/cool grading. Historical sound: low outdoor wind, occasional cloth flutter, chariot creaks near entry and a quiet equipment snap/rattle near the broken bow. The final empty-chariot scene feels quieter. Keep the supplied 61.81-second narration at its original speed. There is no thunderstorm in this episode. *(Do **not** reuse this wind-only ambience bed on S02E02 or future episodes; use lowered melodic background music per Section 4.)*

## S01E05 treatment (v2 — historical build; audio bed superseded for S02E02+)

Uses the supplied `65.95 s` narration (`Generated Audio December 31, 2026 - 2_47PM.wav`, preserved untouched in `ep5-v2/audio/recordings/`; earlier `production/` build preserved separately). Exact signature Ep 3/4 `കഥാനേരം` branding overlay (`S01 / E05` in `DejaVuSans`, `ദ്രോണാചാര്യർ` footer, stronger daytime top scrim + drop shadow). Localized character/cloth/flag/horse/elephant animation (`cv2.remap`), volumetric golden sun shafts, tear glint (`SH04b`), sword glint (`SH05b`), flickering distant camp lamp (`SH06`), story-arc LUT progression (`golden_ochre` → `moral_split` → `cold_grief` → `still_amber` → `twilight_slate` → `epilogue_night`), 7 story-motivated transitions (dust-sweep, wind whip, shadow dip, sharp emotional cut, exhale dissolve, mist dissolve, dignified fade-through-black), 18 CC0 SFX cues + act-shaped S01E03 wind bed (dropping sharply at `43.1 s`), stereo `-16.0 LUFS` mix, animated Malayalam captions (`.ass`/`.srt`/`.vtt`), and graded cover JPG. *(Historical only: S02E01 also used a synthesized filtered-noise forest ambience bed at `-26 dBFS`, which the user flagged as annoying white noise. Never repeat either noise bed on S02E02+; follow Section 4 instead.)*
