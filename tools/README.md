# Episode writing tools — active workflow

- `build_expanded_seasons.py` — **active builder for v0.3 expanded Seasons 2–8 (hooks & cliffhangers edition).** Compiles `planning/writing/expanded/season02.txt`–`season08.txt` plus metadata from `season02.py`–`season08.py` into 68 expanded episode packages (**250 named parts**, standalone `parts/part-*.md` and `parts/PART_*_TAGGED.txt`), updated season indexes/bibles, and series-level `WRITING_MANIFEST.json`, `WRITING_DASHBOARD.md`, and `AUDIO_INDEX.md` (with live Season 1 v0.2 stats). Leaves archives, character registries, and media completely untouched.
- `build_episode_packages.py` — original v0.1 builder (now guarded so `--refresh` refuses to overwrite v0.2 Seasons 2–8 unless `--allow-overwrite-v02` is explicitly passed).
- `validate_episode_packages.py` — validates S01 (v0.1, 6 beats, <120s) AND S02–S08 (v0.2 expanded multipart, 219 parts, no 120s cap, clean-audio parity, zero stray Latin outside tags, cast links, local links, `archive/originals/` SHA-256, and `archive/pre-detail-rewrite/` presence).

Run `python3 tools/validate_episode_packages.py` after edits. (The obsolete `build_season_indexes.py` constructor has been removed.)

## Media archival & storage tool

- `archive_to_github.py` — archives heavy generated media (`.mp4`, `.wav`, `.mp3`, `.zip`, `.dat`, episode/demo/trailer images, and `finish/` copies) to **GitHub Releases** (2 GiB max per asset, zero `.git/` bloat) with SHA-256 + remote size verification recorded in `planning/GITHUB_STORAGE_MANIFEST.json` and `planning/GITHUB_STORAGE.md`. Subcommands: `list`, `upload`, `audit`, `restore`, `prune` (dry-run by default; requires `--confirm-delete` and re-verifies remote assets before deleting). Never touches `characters/`, scripts, docs, captions, or tracked metadata.

---

## Earlier character tooling notes



For ongoing image generation use `render_records.py`: it persists per-subject outputs and refreshes image status/gallery links without rebuilding the original design briefs or resetting their creation timestamps. The render queue and event history are saved under planning. `build_review_html.py` builds an offline, searchable image gallery; it only references existing images and never generates or edits artwork. `validate_library.py` checks structure and actual image provenance.

`build_character_library.py` builds draft documents from the explicit individual design seeds and the original character registry. It scans actual `previews/review-sheet-v*` files before reporting rendered status. It never generates images. `build_season_indexes.py` preserves the existing episode order and builds planning-only episode pages.

These are initial construction tools, not general editors. Re-running them overwrites generated Markdown and resets its creation timestamps. Do not rerun after manual edits or user approval without first preserving those edits and extending the builder. Image files, exact prompt files and `previews/GENERATION_LOG.md` are not overwritten by these builders. No builder may be used to infer user approval.
