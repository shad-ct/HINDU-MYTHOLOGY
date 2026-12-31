# Episode writing validation

Run: 2026-12-31T18:58:45+05:30

**Result: FAIL**

- 154 existing CH records plus 73 separate EXP records; IDs/slugs do not collide.
- Season 1 (v0.1 preserved): 12 episodes, 72 shots, 1050 Malayalam words, below 120s.
- Seasons 2–8 (v0.3 deep storytelling): 68 episodes, 236 named parts, 38736 Malayalam words, runtime_limit=None (no short cap).
- All 236 standalone parts/part-*.md and parts/PART_*_TAGGED.txt files match source text with valid inline <expression> tags and zero stray Latin.
- Total series writing words: 39786 (1050 S01 v0.1 + 38736 S02–S08 v0.3).
- 13907 local links checked across writing-owned Markdown, planning indexes and standalone part sheets.
- 8 archive/originals copies match preserved SHA-256 values (redundant root draft copies cleaned up).
- Pre-detail-rewrite v0.1 backup and pre-v03-deep-rewrite v0.2 backup both intact.
- No image, audio or video generation is executed by the writing builders or this validator.

## Limits

This validates file coverage, expanded source-to-package text parity, tag validity, cast references, local links, runtime-policy compliance, and archive integrity. It does not certify primary-verse accuracy, native Malayalam fluency, artistic quality, actual AI Studio narration durations, media existence, or final approval. Web URLs are references, not live link-health checks.

## Issues

- S01E04 clean narration mismatch
- S01E04 script/audio mismatch
- Broken link seasons/season-01/episodes/episode-12/IMAGE_SEQUENCE.md -> production/assets/S01E12-SH04-v01.png
- Broken link seasons/season-01/episodes/episode-12/IMAGE_SEQUENCE.md -> production/assets/S01E12-SH05-v01.png
- Broken link seasons/season-01/episodes/episode-12/IMAGE_SEQUENCE.md -> production/assets/S01E12-SH06-v01.png
