# Series work log and backlog

**Active scope: eight seasons, 80 complete written draft packages, while character images continue in the background.** The latest user instruction explicitly expanded beyond Seasons 1–4 and requested Malayalam AI Studio text with expressions for every episode. The older character-first writing hold is superseded; no final source, language, asset or publication approval is inferred.

[Writing dashboard](planning/WRITING_DASHBOARD.md) · [Audio copy index](planning/AUDIO_INDEX.md) · [Source queue](planning/WRITING_RESEARCH.md) · [Image progress](planning/CHARACTER_RENDER_PROGRESS.md) · [Earlier project log](planning/history/BACKLOG_PRE_WRITING.md)

## What has been written

| Area | Current state | Evidence |
| --- | --- | --- |
| Whole series identity and flow | Drafted for all eight roadmap seasons | planning/SERIES_BIBLE.md |
| Season folders, story bibles and cast indexes | Eight complete draft sets | seasons/season-01 through season-08 |
| Episode story, world and script | 80 original six-scene editorial drafts | Per-episode STORY.md and SCRIPT.md |
| Malayalam audio copy and expressions | 80 expressive sheets plus 80 clean narration copies | Per-episode AUDIO.md / AUDIO_CLEAN.md |
| Scene casts and state variants | 480 shot assignments, plus optional/context roles | CAST.md, SHOT_LIST.md, all-series appearances |
| Episode still/motion directions | Six linked image and motion specifications per episode | VISUALS.md and ANIMATION.md |
| Captions, title, description, hashtags, cover | Drafted for every episode | CAPTIONS.md and PUBLISHING.md |
| Additional characters | 73 individual/group written profiles and prompt/state plans | Separate EXPANSION_REGISTRY.json and SEASONS_05_08.md |
| Source and review tracking | Actual retrieval levels and specific unresolved issue per episode | SOURCES.md and WRITING_RESEARCH.md |
| Structural verification | Recorded separately with limits | planning/WRITING_VALIDATION.md |
| Local version tracking | Baseline exists; writing checkpoint committed after checks | Git log; background render changes kept out of writing commit |

“Written” means a concrete reviewable draft exists. It does not mean every verse is checked, every Malayalam phrase is performance-approved, or the video/audio/media exists.

## Work log and rationale

| Work | Why | How / tools | Result |
| --- | --- | --- | --- |
| Inspect existing folders and original notes | Recover actual order and avoid destroying ongoing render work | rg, shell reads, registry inspection | 45 planning-only episode folders and four original season references identified; Season 2 recovered from 02.md |
| Open narrative writing | Latest instruction requested scripts now, parallel to images | Explicit user scope change recorded in decisions | Earlier waiting dependency removed for writing only |
| Extend to all roadmap seasons | User clarified that Seasons 1–4 were references, not the full requested scope | Original eight-season roadmap; supplied Season 5 topics; new editorial selection for 6–8 | 80 episodes across 8 seasons |
| Author narrative beats and Malayalam voice-over | Replace empty scope pages with usable material | Authored per-season Python data, six unique narration/staging beats each | 480 concrete scenes with outcomes and next-story invitations |
| Research source-sensitive distinctions | Avoid unlabelled tradition mixtures | Web search/open and existing ledger | Vrikasura, Andhaka, Vrinda, Sahadeva proposer and regional provenance decisions; failed frame fetches kept pending |
| Add expanded cast without queue collision | Background images still write original registry | Separate EXP namespace, individual look seeds, per-episode references | 73 new written entries; zero new media generation from writing task |
| Render Markdown and indexes | Keep script, clean audio, prompts and cast links consistent | tools/build_episode_packages.py, Python 3, UTF-8 Markdown | Twelve specialist files plus README per episode, season and series navigation |
| Validate and checkpoint | Make the change inspectable and recoverable | tools/validate_episode_packages.py, archive hashes, Git path-scoped staging | Validation report and separate writing commit |

The writing session began on 2026-12-30 local time and continued into 2026-12-31. Package timestamps are actual document-render times in WRITING_MANIFEST.json. No active writing duration was measured; the date span is not a claim of continuous work hours. Original draft and archive bytes remain preserved.

## Open work, in production order

| ID | Task | State | Dependency / exit evidence |
| --- | --- | --- | --- |
| STORY-001 | Verify every selected source passage and version | Partial/open | Episode SOURCES.md exact claims, edition and checked verses |
| STORY-002 | Review all eight season selections and transitions | Written draft/open review | S06–S08 lists explicitly proposed; chronology/source shifts checked |
| LANG-001 | Fluent/native Malayalam read-through and idiom pass | Pending | Corrections logged per episode; no implied approval |
| LANG-002 | Pronunciation and expression audition | Pending | Actual AI Studio sample with consistent voice |
| CHAR-003 | Continue original 154-subject image queue | Separate ongoing workflow | Live render progress, actual file provenance |
| CHAR-005 | Record visual feedback and approvals | Pending | Explicit review, never inferred from generation |
| CHAR-006 | Missing angles, emotions and episode-specific states | Pending | Each on-screen CAST.md requirement has an inspected reference |
| CHAR-007 | Verify and merge new EXP cast when ready | Written drafts only | Reviewed iconography, permanent ID reconciliation; do not reset image queue |
| AUDIO-001 | Select actual narrator and generate pilot audio | Pending | Voice/model/settings recorded; measured duration and listening pass |
| PILOT-001 | Produce S01E01 pilot | Pending | Source, Malayalam, references, voice, images, movement and phone QA |
| EP-002 | Retime scenes/captions to real speech | Pending | Approved audio; no invented SRT timestamps |
| EP-003 | Create and inspect final episode media | Pending | Unique stills/motion, identity/anatomy and source continuity |
| RELEASE-001 | Choose launch dates/time and build buffer | Pending | Pilot throughput and actual audience timezone/analytics |
| RELEASE-002 | Publish in preserved/proposed reviewed order | Pending | Final approvals and platform-ready exports; nothing uploaded |

## Timeline and next action

The next concrete production step is a source-and-language pass on S01E01, followed by a name/voice audition and measured pilot. Research can continue on uncertain later traditions while images render. Three releases/week remains a proposal: roughly 27 continuous calendar weeks for 80 releases, or 29 weeks if every season starts in a fresh week. No dates or publishing jobs are booked.

Every season has its own BACKLOG.md; every episode has its own task state, reasons, tools, source issue and next dependency. Older season logs are preserved as BACKLOG_PRE_WRITING.md. Authored data is the repeatable source of the generated Markdown; preserve manual edits before any --refresh run.
