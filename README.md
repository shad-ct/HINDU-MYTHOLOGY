# കഥാനേരം — Hindu mythology production library

**Current phase: character design and visual review.** The full series rewrite and episode scripts are queued after character review, following the user's latest instruction. No episode is marked production-ready.

## Open these first

- [Searchable offline character gallery](characters/REVIEW.html) — filter by name, season and rendered status; opens full-size saved sheets.
- [Live render progress](planning/CHARACTER_RENDER_PROGRESS.md) — the full 154-subject image-generation queue and per-subject execution history.

- [Character review gallery](characters/REVIEW.md) — actual images as they become available.
- [Complete character library](characters/README.md) — 154 unique Seasons 1–4 subjects, each with an individual proposed look, state plan, angles, emotions and generation prompts.
- [Project backlog and work log](BACKLOG.md) — completed work, open tasks, tools and timing.
- [Theme and production decisions](planning/DECISIONS.md) — realistic cinematic direction, palette, language and review gates.
- [Research and correction ledger](planning/RESEARCH.md) — checked claims, source limits and unresolved traditions.
- [Google AI Studio and release plan](planning/AUDIO_AND_RELEASE.md) — voice audition and relative schedule.

## Season navigation

| Season | Subject | Episodes | Current state |
| --- | --- | --- | --- |
| [01](seasons/season-01/README.md) | മഹാഭാരതം | 12 | Character preparation; scripts pending |
| [02](seasons/season-02/README.md) | ശിവകഥകൾ | 8 | Roadmap recovered from 02.md; scripts pending |
| [03](seasons/season-03/README.md) | കൃഷ്ണകഥകൾ | 8 | Character preparation; scripts pending |
| [04](seasons/season-04/README.md) | രാമായണം | 17 | Character preparation; scripts pending |

The episode release sequence is preserved. It is an anthology sequence where applicable, not a continuous historical chronology. The original notes remain at the root for comparison and are also preserved in [archive/originals](archive/originals/MANIFEST.json), with SHA-256 checksums. These older notes are not the newly rewritten production canon.

## Reading the statuses

**Written specification** means a document exists. **Generated draft** means an actual rendered image exists. **Inspected** records visible strengths and defects. **Approved** requires an explicit user decision. Missing images and missing state variants stay pending; no prompt or empty folder is passed off as an asset.

Character production documents are English, with Malayalam display names. Audience-facing episode scripts, dialogue, titles and descriptions will be Malayalam. The intended audience is primarily Malayalam-speaking adults/general viewers in the Middle East. All episodes are designed for vertical 9:16 delivery.

## Structure

```text
characters/
  README.md                 complete master descriptions and links
  REVIEW.md                 rendered-image review gallery
  registry.json             stable IDs, aliases, scope and image paths
  FUTURE_ROSTER.md           provisional later-season names
  <character>/
    DESIGN.md               individual look, continuity and asset status
    TURNAROUND.md           six-view specification
    EXPRESSIONS.md          eight core + four optional studies
    PROMPTS.md              portrait, sheet, states, props and motion prompts
    BACKLOG.md              task status, rationale, tools and work log
    SOURCE_DRAFT.md          original design appendix where available
    previews/               actual versioned renders, prompts and generation logs
seasons/season-01..04/
  README.md                 ordered season plan and character links
  BACKLOG.md                season tasks and work log
  episodes/episode-XX/       episode scope and backlog; scripts pending review
planning/                   decisions, research, audio and schedule
archive/originals/          preserved source files and checksums
tools/                      repeatable document builder and validation
```

## Review method

Start with rendered character sheets. Give changes as: **character → feature → desired change**. Feedback can approve a visual direction without approving every face or state. Revisions receive new filenames; an older image is retained. Full angle, expression, prop and age-state coverage follows the identity review. Episode writing then uses the reviewed library.
