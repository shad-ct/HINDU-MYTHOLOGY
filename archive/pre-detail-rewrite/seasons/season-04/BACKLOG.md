# Season 04 — work log and backlog

Written package checkpoint: 2026-12-31T01:39:08+05:30.

| Task | State | Evidence / dependency |
| --- | --- | --- |
| Episode ordering | Preserved for S01–S05; proposed for S06–S08 | README.md |
| Narrative flow and worlds | Written draft | STORY_BIBLE.md |
| All 17 episode scripts | Written draft | Per-episode SCRIPT.md, not approved |
| Malayalam audio text and expressions | Written draft | AUDIO_INDEX.md, per-episode AUDIO.md and AUDIO_CLEAN.md |
| Cast and state mapping | Written draft | CAST.md and all-series appearances |
| Image/motion/thumbnail directions | Written draft | Per-episode production files |
| Exact source passage checks | Open | Every SOURCES.md; no finalisation |
| Malayalam read-aloud and voice choice | Open | Native review, real AI Studio audition |
| Required character states and images | Open | Background image process plus explicit added-state queue |
| Final episodes and publication | Open | Pilot, measured audio, media QA and approval |

## Why and how

The user explicitly requested complete writing while images continue, then expanded scope to all eight roadmap seasons. This supersedes the old writing hold. Authored scene data is rendered by Python 3 into linked Markdown, with no media calls. Git records the writing change separately from concurrent render changes.

## Next work and timing

Resolve source questions in release order, perform Malayalam read-through, audition a voice, retime a pilot, inspect every used state, then build a release buffer. No elapsed writing hours or fixed production dates are claimed. Suggested release cadence is three/week only after readiness. Episode BACKLOG.md files list every dependent task and its rationale.

Earlier logs, where present, remain in BACKLOG_PRE_WRITING.md as historical evidence rather than current status.

## Character render delivery — 2026-12-31T01:52:31+05:30

All 51 subjects in this season's planned source roster now have actual base review sheets in the shared character library. Individual approvals, required alternate states, episode-specific cast audit and scene production remain pending. Tools: built-in imagegen, local record/index helpers, image decoding and checksum validation. Shared characters reuse the same file rather than receiving a conflicting season-specific face.
