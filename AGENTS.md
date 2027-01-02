# Project instructions

## Audio before video — explicit user instruction

For every new episode, trailer or other narrated video:

1. Write and send the complete Malayalam audio script to the user first, using inline English `<expression>` tags such as `<softly>`, `<pause>` or `<chuckle>` where appropriate. Put the copy-ready script in chat, not only in a file link.
2. Let the user record it in their preferred Google AI Studio workflow. Use the supplied recording before generating the video and supporting visual assets. Do not make a music-only video first as the default.
3. Measure and, when requested, edit the actual recording. Build and time the picture and captions around that audio.

Honor an explicit user exception or an already supplied recording without asking for permission again. Do not introduce a separate approval requirement. A request that only updates these workflow preferences does not itself request a new render.

Detailed script format: `planning/AUDIO_EXPRESSION_STANDARD.md`. Preserve user recordings and existing media; save edits as separate files.

## Episode 4 exception — historical (S01E04 simple-cut v1)

For the original S01E04 v1 cut only, the user asked for narration and Malayalam captions with simple cuts and no added effects, music, sound-effect beds, cinematic filters, or decorative animation. The user subsequently asked for full effects again on S01E05 and future videos.

## Effects, animation, branding and finished-folder standard — explicit user preference (reconfirmed for S01E05 v2 and future videos)

- Apply scene-appropriate character/cloth animation (`cv2.remap` localized breathing, gestures, billowing cloth/flags, specular glints), camera moves, atmospheric VFX, progressive story-arc color grading LUTs, story-motivated visual transitions (dust-sweep, wind whip, shadow dip, sharp cut, mist dissolve, fade-through-black), **quiet, soothing, epic, story-matched background music** assembled via `2.0–2.5 s` equal-power crossfades from the **user-approved 4-track Mixkit library** (`#21` *Indian Meditations*, `#127` *Valley Sunset*, `#587` *Discover*, `#614` *Silent Descent* — 12 labeled situational cues in `planning/MUSIC_LIBRARY.md` / `planning/music_library.json`, normalized to **`-35.0 LUFS`** [`-34` to `-36 LUFS`] pre-duck, presence-carved EQ, strongly sidechain-ducked beneath narration with `ratio=6`, gentle swells only in pauses — **NO synthetic white/pink/brown-noise ambient beds, wind-hiss loops, or modern/electronic beats like `#184`/`#205`/`#525`**), and optional sparse CC0 one-shot SFX placed in measured breath pauses (stereo `48 kHz` master calibrated to `-16.0 LUFS`, TP `≤ -2.0 dBFS`) to **S02E02 and all future videos** by default.
- **Approved music & no white-noise beds — explicit user fix (2027-01-01):** Never synthesize filtered noise (`rng.standard_normal`, lowpass/bandpass "breeze/wind/leaf-rustle/air" generators like the superseded S02E01 `synthesize_forest_ambience()`), reuse looped wind-only ambience WAVs (like S01E03's wind bed), or use modern/electronic/out-of-tone music (`#184`, `#205`, `#525`). Always score each scene/act using the labeled situational cues in `planning/MUSIC_LIBRARY.md` (`audio-library/music/cues/*.wav`, gitignored), keeping the narration effortlessly clear on phone speakers. Keep S01E01–S02E01 and the existing trailer unchanged unless asked later.
- Always use the **signature Ep 3/4 `കഥാനേരം` branding overlay** (`NotoSansMalayalam-Bold` `കഥാനേരം` top-left, **`DejaVuSans` for Latin `S01 / EXX`** top-right to avoid missing-glyph `□` boxes, gold hairline divider, Malayalam episode title bottom center, crisp top scrim/drop shadow on daytime frames, faded in/out with the video). Keep `picture-master.mp4` unbranded/uncaptioned.
- Verify Malayalam captions verbatim against `AUDIO_TAGGED.txt`; export `.srt`, `.vtt`, animated `.ass` (`MarginV=265`), and a graded `cover.jpg` with crisp top contrast.
- The user explicitly confirmed on S01E05: "i need effects bro you may like update the docs too." On S02E02 (2027-01-01), the user explicitly replaced annoying white-noise-like background ambience with quiet, melodic background music lowered beneath narration. Keep S01E01–S02E01 and the existing trailer unchanged unless asked later.
- Match effects to what is happening: visual dust/wind and crisp sparse one-shot equipment sounds for battle; rain/lightning/thunder visuals and brief one-shots when the scene actually calls for a storm; water, fire or divine effects where appropriate. Never run continuous noisy hiss/wind under speech; keep narration clear and captions legible.
- Preserve recordings and existing exports. Save enhanced versions separately (for S01E05, `ep5-v2/` uses the `2_47PM` WAV while preserving `production/` separately) and document their effects sources.
- Stage copies of all **completed narrated** videos and thumbnails in root `finish/` using lowercase names (`s01ep01.mp4`, `s01ep01-cover.jpg`, …) with one consolidated `finish/README.md` catalog (file details, titles, descriptions, hashtags). Do not stage silent previews there.
- Effects improve presentation; do not promise they will remove a platform's AI-generated-content label or change the origin of generated artwork.
- See `planning/POST_PRODUCTION_STANDARD.md` for the complete reusable treatment.

## Finished releases folder (`finish/`) — mandatory for every completed episode

After finishing **every** new narrated episode (or completed trailer), always update root `finish/`:

1. **Copy** (never move or delete originals) the final branded, captioned MP4 and its cover thumbnail image into `finish/` using lowercase season/episode naming:
   - Video: `sXXepYY.mp4` (e.g. `s01ep01.mp4`, `s01ep05.mp4`, `s02ep01.mp4`)
   - Thumbnail/cover: `sXXepYY-cover.jpg` (optional companion `sXXepYY-thumbnail-landscape.jpg` when created)
2. **Update the single consolidated catalog `finish/README.md`** with an entry containing: video filename, thumbnail filename(s), resolution/fps/duration/file size/audio codec/channels/sample rate/LUFS/peak, source export path, episode title, copy-ready description, hashtags, and pinned discussion prompt.
3. **Do not** add silent previews (such as the provisional `S01E06`–`S01E12` silent renders) to `finish/` until they are recorded, animated, captioned, mixed, and verified.

## GitHub storage & local space-saving workflow — mandatory after every completed episode

To keep local disk usage small without sacrificing assets or bloating `.git/` (and to stay below GitHub's 100 MiB per-file Git push limit):

1. **Keep in Git `main`:** scripts, docs, captions (`.srt`/`.vtt`/`.ass`), manifests, build tools, `finish/README.md`, `planning/GITHUB_STORAGE.md`, `planning/GITHUB_STORAGE_MANIFEST.json`, and `characters/` reference PNGs (needed for visual consistency). Do **not** commit `.mp4`, `.wav`, `.mp3`, `.zip`, `.dat`, or episode/demo/trailer images to Git (`.gitignore` excludes them).
2. **Upload heavy media to GitHub Releases:** After finishing and verifying each episode (and staging it in `finish/`), run:
   ```bash
   python3 tools/archive_to_github.py upload --tag sXXepYY --title "SXXEYY — <title>"
   python3 tools/archive_to_github.py audit
   ```
   This uploads the complete episode media archive (`sXXepYY-media.tar`) plus standalone `finish/` copies (`sXXepYY.mp4`, `sXXepYY-cover.jpg`, etc.) to a GitHub Release and verifies remote byte size and SHA-256 digest before recording them in `planning/GITHUB_STORAGE_MANIFEST.json`.
3. **Commit & push `main`:** Commit and push updated scripts, docs, `finish/README.md`, and `planning/GITHUB_STORAGE*` files to `origin/main`.
4. **Local cleanup (to save disk space):** Only **after** remote Release verification passes, prune older completed episodes locally using `tools/archive_to_github.py prune --tag <old-tag> --mode <final-only|exports-only|all-media> --confirm-delete` (default dry-run without `--confirm-delete`). **Always keep locally:**
   - `characters/` reference assets and specs
   - all scripts, docs, captions, build scripts, and manifests
   - the latest completed episode (and any in-progress/unrecorded WIP episodes)
   - `finish/README.md` catalog

Restore any pruned episode later with `python3 tools/archive_to_github.py restore --tag <tag>`. See `planning/GITHUB_STORAGE.md`.

## Batch preparation exception — Season 1 Episodes 6–12

The user explicitly requests recording-ready audio MD files for Episodes 6–12 and generation of their images, videos and image-order/usage documentation now. Prepare per-episode assets and provisional silent picture previews before the future recordings as an explicit exception to the normal audio-first media order. Preserve Malayalam narration with English expression tags in each MD. Use supplied recordings for final narrated versions and caption timing; do not present silent previews as completed narrated episodes. Keep media, prompts, ordering and status in each episode folder. Episode 5 uses the newly supplied 2_47PM WAV, preserving the older build separately.

## Detailed storytelling — Season 2 onward

The user requests a complete detail-led rewrite from Season 2 through all remaining seasons. Write for viewers learning the stories for the first time: explain character relationships, motivations, origins, connected subplots and consequences. Remove the former one-minute target and two-minute ceiling. Add episodes or Episode 1 Part A/B/C (and further parts) wherever a natural story division needs space; do not force six scenes or a fixed part count. Keep a coverage ledger and distinguish textual/regional variants instead of silently combining them. Preserve old drafts and existing recordings/media. The larger rewrite has its own work in progress; an image-only continuation does not imply it is complete.

## Latest production scope — Season 1 Episodes 6–12 images only

The user explicitly narrowed this continuation to still images and supporting image-order/prompt documentation. Continue from Episode 6, reuse completed usable images, finish missing shots, and save corrections as new versions. Do not create new videos, silent previews, audio, or narrated exports in this continuation. Preserve existing previews and recordings. The selected image delivery is indexed in `seasons/season-01/IMAGE_DELIVERY_EP06-12.md`.
