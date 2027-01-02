# Episode writing validation

Run: 2027-01-01T11:06:51+05:30

**Result: FAIL**

- 154 existing CH records plus 73 separate EXP records; IDs/slugs do not collide.
- Season 1 (v0.1 preserved): 12 episodes, 72 shots, 1161 Malayalam words, below 120s.
- Seasons 2–8 (v0.3 deep storytelling): 68 episodes, 250 named parts, 50469 Malayalam words, runtime_limit=None (no short cap).
- All 250 standalone parts/part-*.md and parts/PART_*_TAGGED.txt files match source text with valid inline <expression> tags and zero stray Latin.
- Total series writing words: 51630 (1161 S01 v0.1 + 50469 S02–S08 v0.3).
- 14229 local links checked across writing-owned Markdown, planning indexes and standalone part sheets.
- 8 archive/originals copies match preserved SHA-256 values (redundant root draft copies cleaned up).
- Pre-detail-rewrite v0.1 backup and pre-v03-deep-rewrite v0.2 backup both intact.
- No image, audio or video generation is executed by the writing builders or this validator.

## Limits

This validates file coverage, expanded source-to-package text parity, tag validity, cast references, local links, runtime-policy compliance, and archive integrity. It does not certify primary-verse accuracy, native Malayalam fluency, artistic quality, actual AI Studio narration durations, media existence, or final approval. Web URLs are references, not live link-health checks.

## Issues

- Broken link README.md -> trailers/series-launch/exports/Kathaneram-series-trailer-narrated.mp4
- Broken link README.md -> demos/S01E01/exports/S01E01-narrated.mp4
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E06-SH01-v01.png
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E06-SH02-v01.png
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E06-SH03-v01.png
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E06-SH04-v01.png
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E06-SH05-v01.png
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E06-SH06-v02.png
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> AUDIO_GENERATION.md
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> SHOT_LIST.md
- Broken link seasons/season-01/episodes/episode-06/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/source/image-manifest.json
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E12-SH01-v01.png
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E12-SH02-v01.png
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E12-SH03-v01.png
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E12-SH04-v01.png
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E12-SH05-v01.png
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E12-SH06-v01.png
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> AUDIO_GENERATION.md
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> SHOT_LIST.md
- Broken link seasons/season-01/episodes/episode-12/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/source/image-manifest.json
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E07-SH01-v02.png
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E07-SH02-v01.png
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E07-SH03-v01.png
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E07-SH04-v01.png
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E07-SH05-v01.png
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E07-SH06-v01.png
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> AUDIO_GENERATION.md
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> SHOT_LIST.md
- Broken link seasons/season-01/episodes/episode-07/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/source/image-manifest.json
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E11-SH01-v01.png
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E11-SH02-v01.png
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E11-SH03-v01.png
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E11-SH04-v01.png
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E11-SH05-v01.png
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E11-SH06-v01.png
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> AUDIO_GENERATION.md
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> SHOT_LIST.md
- Broken link seasons/season-01/episodes/episode-11/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/source/image-manifest.json
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E09-SH01-v01.png
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E09-SH02-v01.png
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E09-SH03-v01.png
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E09-SH04-v01.png
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E09-SH05-v01.png
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E09-SH06-v01.png
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> AUDIO_GENERATION.md
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> SHOT_LIST.md
- Broken link seasons/season-01/episodes/episode-09/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/source/image-manifest.json
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E10-SH01-v01.png
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E10-SH02-v01.png
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E10-SH03-v01.png
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E10-SH04-v01.png
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E10-SH05-v01.png
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E10-SH06-v01.png
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> AUDIO_GENERATION.md
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> SHOT_LIST.md
- Broken link seasons/season-01/episodes/episode-10/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/source/image-manifest.json
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E08-SH01-v01.png
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E08-SH02-v01.png
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E08-SH03-v01.png
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E08-SH04-v01.png
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E08-SH05-v01.png
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/assets/S01E08-SH06-v01.png
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> AUDIO_GENERATION.md
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> SHOT_LIST.md
- Broken link seasons/season-01/episodes/episode-08/production/source/IMAGE_SEQUENCE-before-images-only.md -> production/source/image-manifest.json
- Broken link seasons/season-01/episodes/episode-05/ep5-v2/README.md -> ../../../../finish/README.md
