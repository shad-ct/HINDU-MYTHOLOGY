# Background music standard — replace white-noise ambient beds — 2027-01-01

Explicit user feedback after S02E01 ("the background sound which is so annoying... like the white noise kind of sound... add background music itself... and also lower the sound a little bit for the background music so that we can actually hear the narration"):

- **No white/pink/brown-noise or wind-hiss beds (S02E02 onward):** Never synthesize filtered noise beds (such as S02E01's `synthesize_forest_ambience()` at `-26.0 dBFS`) or reuse continuous wind-only ambience loops (such as S01E03's wind WAV) underneath narration.
- **Approved epic 4-track Mixkit library (user auditioned & approved 2027-01-01):** Use **`#21` *Indian Meditations*** (Ahjay Stelino), **`#127` *Valley Sunset*** (Alejandro Magaña), **`#587` *Discover*** (Eugenio Mininni), and **`#614` *Silent Descent*** (Eugenio Mininni), pre-cut into **12 labeled situational cues** in [MUSIC_LIBRARY.md](MUSIC_LIBRARY.md) / [music_library.json](music_library.json) (gitignored audio in `audio-library/music/`). Crossfade cues smoothly (`2.0–2.5 s` equal-power cosine) to match each scene's emotion for a soothing, epic storytelling experience. Rejected/excluded tracks: `#184` (modern beat), `#205` (noisy percussion), `#525` (excluded by user).
- **Quiet, melodic, story-matched background music (mandatory default for S02E02+):** Normalized to **`-35.0 LUFS`** (`-34.0` to `-36.0 LUFS` pre-duck), shaped with HPF `60 Hz`, `-3.5 dB` presence dip at `2.4 kHz` (`Q=1.0`), LPF `10.5 kHz`, and strongly sidechain-ducked beneath narration (`threshold=0.025:ratio=6:attack=15:release=380`), keeping ≥ `16 dB` voice-over-music separation during active speech.
- **Sparse CC0 one-shot SFX only:** Optional brief, realistic one-shot SFX placed in measured breath pauses (never continuous hiss/noise beds).
- **Existing exports preserved:** Keep S01E01–S02E01 and the existing trailer unchanged unless separately requested.

Full spec: [POST_PRODUCTION_STANDARD.md](POST_PRODUCTION_STANDARD.md).

---

# Post-production v2, branding & `finish/` catalog standard — 2026-12-31

Reconfirmed and expanded during S01E05 v2 (`ep5-v2/` using `2_47PM` WAV; earlier `production/` build preserved separately):

- **Signature Ep 3/4 branding overlay:** All branded `clean` and `captioned` exports reuse the `കഥാനേരം` / `S01 / EXX` / gold-hairline / footer-title layout, rendering Latin codes in **`DejaVuSans.ttf`** (never `NotoSansMalayalam`, preventing tofu boxes `□`), with stronger daytime top scrim + soft Gaussian drop shadow and smooth fade-in/fade-out.
- **Character animation, VFX, grading & transitions:** Localized C¹ `cv2.remap` character/cloth/flag/creature animation, volumetric sun shafts, rolling mist/dust, 3-layer parallax particles, progressive story-arc LUTs, and story-motivated visual transitions (dust-sweep, wind whip, shadow dip, sharp emotional cut, soft exhale dissolve, cool mist dissolve, fade-through-black).
- **Audio & SFX mastering *(superseded for S02E02+ by the 2027-01-01 background music decision above)*:** Historical S01E05/S02E01 builds used stereo `48 kHz` sidechain-ducked outdoor/forest noise ambience + CC0 SFX calibrated to **`-16.0 LUFS` integrated, true peak `≤ -2.0 dBFS`**. From **S02E02 onward**, replace ambient noise beds with quiet, melodic background music (`-34` to `-36 LUFS` pre-duck) + sparse CC0 one-shot SFX, keeping the `-16.0 LUFS` / `≤ -2.0 dBFS` master spec and 5 waveform proof PNGs.
- **Consolidated finished folder:** Root [finish/](../finish/) holds copied final narrated videos and thumbnails named `s01ep01`…`s01ep05` (plus the series trailer) alongside a single catalog [finish/README.md](../finish/README.md) with all file specs, titles, descriptions, and hashtags. Silent previews (`S01E06`–`S01E12`) stay out of `finish/` until narrated and completed.

Full spec: [POST_PRODUCTION_STANDARD.md](POST_PRODUCTION_STANDARD.md).

---

# Detail rewrite & multipart structure decision — Seasons 2–8 (v0.2)

The user explicitly directed that from **Season 2 onward** (S02–S08), scripts must stop reading like quick under-one-minute reminders and instead explain **full world-story context, side characters, lineages, subplots, causal connections, and tradition distinctions**:

- **No short-runtime limit for Seasons 2–8:** Remove the 45–55 second target and the <2-minute ceiling. Runtime follows the story and measured AI Studio recording.
- **Named multipart sub-episodes:** Preserve existing episode IDs (`S02E01`–`S08E08`) for roadmap and registry continuity, and expand each into deeply dramatized named parts (`Part A`–`Part E`, **236 parts total**, **38,736 spoken Malayalam words** vs 11,489 in v0.2 and 5,961 in v0.1).
- **Version preservation:** Previous v0.1 short drafts and pre-update root `season2.md`–`season6.md` live in `archive/pre-detail-rewrite/`; v0.2 summary scripts live in `archive/pre-v03-deep-rewrite/`. Season 1, existing exports, `characters/registry.json`, and `characters/ASSETS.json` remain untouched.
- **Audio-first & effects defaults preserved:** Record inline `<expression>`-tagged scripts in Google AI Studio before generating part visuals/video, and apply scene-appropriate animation/grading/effects/CC0 SFX per `POST_PRODUCTION_STANDARD.md`.
- **Additional character mentions:** Figures newly foregrounded in v0.2 narration are listed in each episode's `CAST.md` for future registry review without mutating the active image queue.

---

# Current post-production preference — S01E03 onward

The user requests scene-appropriate effects, animation, cinematic filters and sound design for Episode 3 and future videos. They explicitly chose to leave Episodes 1–2 and the existing trailer as delivered. Follow [the post-production standard](POST_PRODUCTION_STANDARD.md), retain the audio-first workflow and save enhanced exports separately. Editing does not guarantee removal of a platform-generated-content label.

**Audio before video — current user instruction:** Send the full Malayalam `<expression>`-tagged script in chat first. Use the supplied AI Studio recording to establish timing before generating the video and supporting visuals. Do not default to a music-only video first. See [project instructions](../AGENTS.md) and [audio standard](AUDIO_EXPRESSION_STANDARD.md).

**Audio script preference:** Use inline English `<expression>` tags (for example `<chuckle>`, `<softly>`, `<pause>`) within Malayalam narration. See [the project standard](AUDIO_EXPRESSION_STANDARD.md). `AUDIO.md` section 2 and `AUDIO_TAGGED.txt` are the primary expressive copies; keep clean narration as a companion.

# Audio-first production order — applies from episode 2 onward

Send the complete Malayalam script in chat with inline English `<expression>` tags before generating any new episode/trailer video or supporting visuals. The user records in Google AI Studio; measure the supplied recording and build picture/captions around it. Do not default to music-only media first. Already supplied audio or an explicit user exception satisfies the relevant step; no separate approval gate is added. Preserve original recordings and earlier exports. See [AGENTS.md](../AGENTS.md) and [audio standard](AUDIO_EXPRESSION_STANDARD.md).

# Active scope update — writing all eight seasons

The latest user instruction supersedes the earlier character-first writing hold below. Write complete detailed packages now while background image generation continues. Scope is the existing eight-season roadmap, expanded into 80 draft episodes. Every episode includes Malayalam AI Studio narration and expression directions. Keep all source-dependent decisions open; no finalisation or approval is inferred. See [series bible](SERIES_BIBLE.md), [dashboard](WRITING_DASHBOARD.md) and [project backlog](../BACKLOG.md).

The earlier direction, preserved below, is historical where it conflicts with this update. Visual identity, language, format and review requirements remain applicable; character review gates final media production, not drafting.

---

# Character-first production decisions

Status: design proposals for user review. No character has been approved.

## Authorised direction

- Rewrite and correct the series while preserving the existing season and episode release order. This is editorial order, not a claim of continuous epic chronology.
- Finish character development and review before writing the new episode production packages.
- Audience: primarily Malayalam-speaking viewers in the Middle East; adult/general audience, not children's programming. Geography does not imply a single religion, nationality or taste.
- Production instructions and image prompts: English. Audience-facing narration, dialogue, captions, titles and descriptions: Malayalam. English performance cues may accompany scripts.
- Realistic cinematic imagery; natural anatomy and materials. Divine bodies retain recognisable selected iconography rather than being reduced to ordinary humans.
- Episode delivery: 1080 × 1920, 9:16. Default editorial target 45–55 seconds; extend when the story needs room, remaining below two minutes. Several planned shots plus an economical four-second loop option.
- Google AI Studio is the preferred Malayalam TTS workflow. Do not generate audio during character review.
- Working project identity: Kataniram / കഥാനേരം, retaining the source alias Kathaa Neram. The user's exact YouTube channel has not been verified; no existing channel artwork has been copied.

## Proposed visual theme

**Ancient lives, immediate emotions.** A cinematic world that feels inhabited: warm skin, imperfect cloth, weathered timber, bronze and restrained gold. The supernatural arrives through scale, light and action; faces remain readable at phone size.

| Use | Colour | Purpose |
| --- | --- | --- |
| Document / title background | Charcoal `#171C20` | Quiet contrast |
| Accent and rule lines | Antique gold `#B89450` | Restrained ceremonial identity |
| Secondary accent | Deep teal `#174B4F` | River / forest continuity |
| Reading surface | Warm ivory `#EEE5D6` | Legible notes and captions |
| Warning / conflict accent | Oxide red `#873D32` | Sparing dramatic emphasis |

This palette belongs to packaging. It must not recolour every character or imply that moral alignment determines complexion. No actor likenesses, TV-series costumes, generic European armour or one-face-for-every-hero generation.

## Review and rollout

The complete Seasons 1–4 roster receives folders and draft design briefs first. Rendered sheets are produced as a review batch, with missing renders explicitly tracked. A sheet is a concept proposal, not a validated turnaround or approved identity. Future Seasons 5–8 remain in the provisional registry until stories are selected.

Choose three releases per week initially, such as Monday / Wednesday / Friday, giving Season 1 four weeks. This is a production judgement, not an algorithm claim. Keep release time relative until audience analytics and the target Gulf timezone are known. Daily release is viable after all 12 final videos and publishing packages have cleared review. No upload or automation is scheduled.

## Definition of ready for episode production

Every on-screen character has a reviewed face, costume, scale, props, angle sheet, expression range and required age/transformation variants. User changes are recorded as revision requests; generation never silently turns a draft into an approval.
