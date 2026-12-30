# Series work log and backlog

## Active correction — render the whole roster

### Resume — 2026-12-31

The built-in image service returned `usage_limit_reached` during the full-roster run. At resumption, 81 actual previews were present and preserved. The provider's reported reset was 2026-12-30 17:38:29 UTC; the next user instruction arrived after that time. The remaining 73 subjects were rebuilt into the missing-only queue. No provider substitution or CLI fallback was used. The old execution cell no longer exists, so the new run resumes from saved files rather than depending on old in-memory jobs. A new hard usage-limit response will stop additional submissions while preserving completed work.

The user explicitly rejected stopping at eight previews. The current task is to generate actual previews for the other 146 subjects and reach 154/154 rendered coverage without another approval checkpoint. Each gets an independent built-in imagegen call, saved image, exact prompt, generation event and updated asset status. Existing eight images remain intact. Live coverage and execution timestamps: [render progress](../../planning/CHARACTER_RENDER_PROGRESS.md). Written briefs alone do not count as rendered characters.

During this run the first gallery-refresh command session ended with signal 143 at 45 rendered subjects. Image generation and per-character saves continued independently. The gallery was refreshed from the actual files, and the finite refresh watcher was restarted with a dedicated local log and recorded process ID. This affected automatic index updates only, not the rendered images. The watcher exits when all 146 queued outcomes have been recorded.

## Status

Character-first preparation is active. All 154 current-roster subjects have draft written design packages. Actual render counts are reported in [characters/REVIEW.md](../../characters/REVIEW.md); the complete image set, all variants and user approvals remain open. Scripts and final videos have not been produced.

## Decisions to carry forward

Preserve the four seasons and existing episode order; rewrite and correct rather than treating earlier prose as verified. Realistic cinematic Indian mythology; portrait 9:16. English production directions, Malayalam audience copy. Google AI Studio TTS. General/adult audience primarily in the Middle East. Character review comes before new scripts. Original files stay intact.

## Work log — 2026-12-30

| Step | What / why | How / tools | Result |
| --- | --- | --- | --- |
| Inspect | Understand source scope before asking preferences | Shell, rg, local Markdown reads | Eight source files; Season 2 file empty; roadmap in 02.md |
| Clarify | Resolve duration, audience, style, assets and sequencing | User conversation | Character-first scope, realistic direction, TTS preference and portrait output established |
| Preserve | Keep original material recoverable | Python 3, shutil, SHA-256 | archive/originals plus byte manifest; originals untouched |
| Research | Identify visual and narrative risks before locking designs | Web search and source reads | Museum iconography, selected Ekalavya/Vrikasura/Ahalya checks, Google TTS docs; research ledger created |
| Reconcile | Avoid repeated faces and name collisions | Explicit alias map and registry parse | 154 unique current subjects; provisional later roster preserved separately |
| Draft | Create reviewable briefs for the whole current cast | Character-specific design seeds, Python document builder | Design, angles, expressions, prompts and backlog per subject; imported old designs clearly marked |
| Generate | Establish a concrete realism proposal for review | Built-in imagegen, one subject per sheet | Actual outputs saved in their own preview folders; incomplete subjects explicitly pending |
| Organise | Preserve season order without prematurely writing scripts | Local linked Markdown | Four season indexes and 45 episode planning/backlog folders |
| Verify | Check completeness, links, archive integrity and honest asset status | Local validation script | Results recorded in planning/VALIDATION.md |

The initial archive command used an unavailable `python` executable and made no copies. It was immediately rerun successfully with `python3`; no source content changed.

## Task backlog

| ID | Task | Status | Dependency / completion evidence |
| --- | --- | --- | --- |
| SERIES-001 | Preserve original sources and checksums | Done | Manifest integrity check |
| SERIES-002 | Define theme, language and production rules | Drafted | User may revise with character feedback |
| CHAR-001 | Reconcile Seasons 1–4 roster | Done as source inventory | Episode on-screen audit still needed |
| CHAR-002 | Write all current-roster design packages | Drafted | 154 individual entries and linked files |
| CHAR-003 | Render base character review sheets | In progress | Actual files only count; see gallery |
| CHAR-004 | Inspect anatomy and identity consistency | In progress | Per-render generation logs |
| CHAR-005 | Record user design decisions | Pending | Explicit feedback, never inferred |
| CHAR-006 | Finish all missing turns, expressions, props and variants | Pending | Reviewed base identity; per-character asset checks |
| STORY-001 | Verify selected tradition for every story | Partial | Research ledger; many passage checks remain |
| STORY-002 | Rewrite series and season narrative guides | Pending | Character review and research |
| EP-001 | Write 45 full Malayalam scripts and audience metadata | Pending | Character review; episode tasks already tracked |
| AUDIO-001 | Audition Google AI Studio voices | Pending | Native Malayalam listening test and measured sample |
| PILOT-001 | Produce one complete vertical episode | Pending | Reviewed characters, script, voice and shot prompts |
| RELEASE-001 | Select launch date and release time | Pending | Pilot throughput and target audience timezone / analytics |
| RELEASE-002 | Release Season 1 in preserved order | Proposed 3/week | Four-week season; no uploads scheduled |

## Timeline and provenance

Work session date is 2026-12-30; local system timezone observed at +05:30. This does not establish the audience's timezone. Per-character creation timestamps are recorded in their backlogs; actual generation events are logged under previews. No work durations were measured, and planning estimates are not reported as elapsed work. Relative production estimates are in [AUDIO_AND_RELEASE.md](../../planning/AUDIO_AND_RELEASE.md).

No browser sign-in, channel edit, upload, external message, paid API runner, audio generation or video rendering was performed. Public-channel search did not establish the user's exact channel identity, so no existing channel brand was assumed.

## Next action

Review rendered identities and material realism; complete outstanding character renders and incorporate revisions before moving into the series rewrite. The backlog deliberately keeps the full scope visible after the first review batch.

## First review-batch inspection priorities

The eight lead sheets are an initial review batch, not the full 154-subject render delivery. Several male faces converge too closely, so facial differentiation is a known open task. Karna's rigid shoulder armour and the blue-brown complexion treatment of Krishna/Rama require review. The complete image library and all variants remain pending; exact prompts and individual observations are saved with each output.

## Review handoff — 2026-12-30

Eight actual sheets are saved: Ekalavya, Karna, Shiva, Krishna, Rama, Sita, Hanuman and Ravana. Each contains four initial body angles and eight expression studies. The remaining 146 current-roster subjects have written briefs and prompt packs but no generated previews. This handoff is a concrete first review batch; it does not close CHAR-003 or CHAR-006. Full opposite-side turns, age/costume states, portrait exports and prop details remain pending. Hanuman's tail attachment needs a dedicated anatomy reference before animation.

Structural verification and asset provenance are in [planning/VALIDATION.md](../../planning/VALIDATION.md) and [characters/ASSETS.json](../../characters/ASSETS.json). The reviewed image files, exact prompts and observed limitations are now available together in the project; none depends on a temporary-only image path.

Final validation caught an indexing bug: the initial image glob also matched `.prompt.txt` provenance files. The builder now admits image extensions only; indexes were rebuilt and validation passed. All eight PNG headers, dimensions, prompt files and inspection logs were checked, and 2,951 local Markdown links resolved. The first asset-manifest link was also checked again after manifest creation. This verifies structure and provenance, not artistic approval or complete source accuracy.
