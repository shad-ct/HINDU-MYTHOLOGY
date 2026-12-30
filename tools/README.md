# Document maintenance

For ongoing image generation use `render_records.py`: it persists per-subject outputs and refreshes image status/gallery links without rebuilding the original design briefs or resetting their creation timestamps. The render queue and event history are saved under planning. `build_review_html.py` builds an offline, searchable image gallery; it only references existing images and never generates or edits artwork. `validate_library.py` checks structure and actual image provenance.

`build_character_library.py` builds draft documents from the explicit individual design seeds and the original character registry. It scans actual `previews/review-sheet-v*` files before reporting rendered status. It never generates images. `build_season_indexes.py` preserves the existing episode order and builds planning-only episode pages.

These are initial construction tools, not general editors. Re-running them overwrites generated Markdown and resets its creation timestamps. Do not rerun after manual edits or user approval without first preserving those edits and extending the builder. Image files, exact prompt files and `previews/GENERATION_LOG.md` are not overwritten by these builders. No builder may be used to infer user approval.
