# Episode writing tools — active workflow

`build_episode_packages.py` renders authored `planning/writing/season01.py` through `season08.py` and the individual added-character seeds into 80 episode packages, eight season bibles/cast/audio indexes and writing manifests. It generates documents only. It does not touch the main character registry, review galleries or background render logs. Added EXP records have their own registry.

After the first build it refuses to overwrite unless `--refresh` is explicit. Preserve manual Markdown edits first; edit authored data and rebuild for consistent scripts, audio and prompts. Timestamps record document render time, not elapsed creative hours. Run `python3 tools/validate_episode_packages.py` after edits; the report states structural limits.

Do not rerun `build_season_indexes.py`: it is the old planning-only constructor and would overwrite current script navigation/status. `validate_library.py` remains the original character/render validation tool; it does not validate all eight writing seasons and may be used by the separate image process.

---

## Earlier character tooling notes



For ongoing image generation use `render_records.py`: it persists per-subject outputs and refreshes image status/gallery links without rebuilding the original design briefs or resetting their creation timestamps. The render queue and event history are saved under planning. `build_review_html.py` builds an offline, searchable image gallery; it only references existing images and never generates or edits artwork. `validate_library.py` checks structure and actual image provenance.

`build_character_library.py` builds draft documents from the explicit individual design seeds and the original character registry. It scans actual `previews/review-sheet-v*` files before reporting rendered status. It never generates images. `build_season_indexes.py` preserves the existing episode order and builds planning-only episode pages.

These are initial construction tools, not general editors. Re-running them overwrites generated Markdown and resets its creation timestamps. Do not rerun after manual edits or user approval without first preserving those edits and extending the builder. Image files, exact prompt files and `previews/GENERATION_LOG.md` are not overwritten by these builders. No builder may be used to infer user approval.
