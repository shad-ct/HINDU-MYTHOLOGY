**Required production order (from episode 2 onward):** Send the complete Malayalam `<expression>`-tagged script in chat first. Use the user’s Google AI Studio recording before generating video or supporting visuals; measure the recording and time the edit around it. No music-only first pass by default. This also applies to trailers. See AGENTS.md and planning/AUDIO_EXPRESSION_STANDARD.md.

# കഥാനേരം — eight-season story and production bible

**Working series scope: eight seasons, 80 preserved episode IDs (S01 v0.1: 12 episodes; S02–S08 v0.3 deep storytelling multipart: 68 episodes, 236 named parts = 248 deliverable units, 38,736 Malayalam words).** The user requested full story detail, side characters, subplots and connections from Season 2 onward, explicitly removing the <1-minute / <2-minute runtime cap and authorising multipart episodes (`Part A`–`Part E`). Previous drafts remain preserved in [archive/pre-detail-rewrite](../archive/pre-detail-rewrite/) (v0.1) and [archive/pre-v03-deep-rewrite](../archive/pre-v03-deep-rewrite/) (v0.2).

[All episode packages](WRITING_DASHBOARD.md) · [AI Studio copy index](AUDIO_INDEX.md) · [Source/revision queue](WRITING_RESEARCH.md) · [Character appearances](../characters/EPISODE_APPEARANCES.md) · [Project backlog](../BACKLOG.md)

## The series viewers will see

Malayalam narration-led portrait stories for a general/adult audience, including Malayalam-speaking viewers in the Middle East. Each episode opens with a concrete question or reversal, supplies the context needed to understand it, follows a decision through its consequence, and only then invites the next story. A story is not labelled a hidden historical fact merely because its telling is unfamiliar.

The project moves between epics, Puranic accounts, Upanishadic encounters and regional devotional/folk traditions. Those are different kinds of sources. A change of tradition or a return to an earlier event must be signalled, not disguised as one universal chronological account.

| Season | Subject and progression | Episodes | Selection status |
| --- | --- | --- | --- |
| [01](../seasons/season-01/README.md) | Mahabharata: exclusion, generosity, war, judgment, love and vows | 12 | Original order retained |
| [02](../seasons/season-02/README.md) | Shiva: devotion, dangerous boons, intervention, repentance and difficult consequences | 8 | Order recovered from supplied 02.md |
| [03](../seasons/season-03/README.md) | Krishna: childhood protection, departure, longing, later missions and friendship | 8 | Original order retained |
| [04](../seasons/season-04/README.md) | Ramayana: early encounters, exile, alliances, Lanka, testimony and return | 17 | Original order retained |
| [05](../seasons/season-05/README.md) | Devi: supplied eight topics, with explicit source/time changes | 8 | Supplied future list retained; full writing newly developed |
| [06](../seasons/season-06/README.md) | Ganesha and Kartikeya: family, wisdom, responsibility and Tamil devotional strands | 9 | New editorial proposal under expanded scope |
| [07](../seasons/season-07/README.md) | Vishnu: preservation, support, rescue, devotion and a textual future narrative | 10 | New collection; not a universal Dashavatara enumeration |
| [08](../seasons/season-08/README.md) | Upanishadic seekers, epic subplots, Kerala folklore and Tamil devotion | 8 | Newly selected; no claim these stories are unknown everywhere |

## Format and dramatic structure

- **Season 1 (v0.1, preserved):** Retains the original 12 six-beat episodes (provisional 45–55s aim, below 2 minutes) alongside its active production batch.
- **Seasons 2–8 (v0.3 deep storytelling multipart, active):** **No 45–55 second target and no 2-minute ceiling.** Runtime follows the story and measured AI Studio recording. Each preserved episode ID (`S02E01`–`S08E08`) is written as immersive, multi-paragraph Kerala Malayalam storytelling split into named sub-episode parts (`Part A`–`Part E`, 236 parts total; **38,736 spoken Malayalam words**, up from 5,961 words in v0.1 — 6.50× — and 11,489 words in v0.2). Characters are introduced before their decisive actions, backstories/lineages and connected subplots are dramatized directly, and conflicting textual or regional traditions are signalled naturally.

Season 1 retains the original six-beat template:

1. Present the problem or extraordinary consequence without giving a misleading factual claim.
2. Establish who is involved and what they want or fear.
3. Advance the action or pressure that makes a decision necessary.
4. Show the decisive choice, confrontation or recognition.
5. Deliver the present story's outcome and its human/divine cost.
6. Close its meaning and introduce the next story without pretending both happen immediately together.

These are narrative beats, not six mandatory motion-model calls. A beat may contain a cutaway or separate before/after still. A battle, transformation, death or entire journey cannot be credibly delegated to one ambient four-second loop.

## Writing and audio contract

Audience-facing scripts, expression notes, titles, descriptions, captions and questions are Malayalam. Production directions and image/motion specifications are English. The scripts use one narrator. Quoted-sounding questions are newly phrased paraphrases, not claims of a verbatim Sanskrit or Malayalam scripture translation.

Each episode provides:

- `STORY.md`: premise, source choice, world, complete treatment and exclusions.
- `SCRIPT.md`: complete Malayalam voice-over, per-scene expression and provisional timecodes.
- `AUDIO.md`: Malayalam AI Studio instruction block, complete expressive narration, name audition list and scene sound plan.
- `AUDIO_CLEAN.md`: a single copyable block containing only the narration.
- `CAST.md`: stable identities, proposed states, exact scene use and optional/context roles.
- `SHOT_LIST.md`: framing, cast, action and time budget tied to scene IDs.
- `VISUALS.md`: original image specification per scene with identity/state anchors.
- `ANIMATION.md`: original per-scene motion directions plus an economical loop edit.
- `CAPTIONS.md`: complete Malayalam reading chunks, without fabricated subtitle timestamps.
- `PUBLISHING.md`: Malayalam title options, description, hashtags, discussion question and a cover prompt.
- `SOURCES.md`: actual retrieval state, unresolved claims and version-selection tasks.
- `BACKLOG.md`: completed written work, reasons/tools, open tasks and production dependencies.

For AI Studio, put the director block in the instruction area and the clean block in the speech input. If expression tags are voiced by the selected model, remove them from spoken input and apply each paragraph's cue separately while preserving the same voice. No specific model or voice was selected, and no model support is newly asserted from memory. The user can use the existing AI Studio workflow with these texts.

## Visual language and identity continuity

Realistic cinematic imagery, natural cloth and material, restrained gold, inhabited South Asian mythic settings, readable emotion at phone size. Divine forms retain their chosen iconography. No actor likenesses, copied television costumes or visual rule that evil means dark skin, disability or a particular community. Preserve the packaging palette in DECISIONS.md while letting story locations have distinct light and texture.

The original CH registry remains the source for its 154 subjects and the active background image process. New EXP records live in [the expansion registry](../characters/EXPANSION_REGISTRY.json) and [additional cast master](../characters/SEASONS_05_08.md), with 73 written profiles. They do not reset or silently increase the existing render queue. A later reviewed merge can assign permanent CH IDs without collisions.

Goddess Kali is not the male Kali of Nala's story. Vanara Nala is not King Nala. Karna's adoptive mother Radha is not devotional Radha. Haridrumata Gautama receives a separate proposed record from Ahalya's Gautama. Vishnu's forms, Devi's manifestations, disguises and reincarnation relationships require deliberate continuity decisions rather than identical costumes everywhere.

CAST.md is a proposed production cast, not the entire source roster. A character named only as context need not be rendered. A group entry needs distinct member faces and roles. Every infant/adult, armour-before/after, disguise, wound and divine form requires the specific reference its shot uses. A base sheet alone cannot certify all those variants.

## Sensitive decisions within the actual stories

Death and injury are generally conveyed through reaction, a meaningful empty prop or an intentional cut. The scripts do not require graphic thumb removal, child killing, decapitation, eye injury, self-immolation or exposed organs. Sita's testimony and Vali's objection retain their emotional and ethical gravity; a tidy slogan must not replace the difficult passage. Naranath's inherited folklore name is not a psychiatric diagnosis. Mythic healing, floods and future narratives are not real medical claims, disaster forecasts or dates for an apocalypse.

These staging decisions serve the selected stories and audience. They do not claim there is only one acceptable artistic or religious interpretation. Exact passages and native/tradition review remain open.

## Sound, captions and export

The default edit from **S02E02 onward** uses clear Malayalam narration over **quiet, soothing, epic, story-matched background music** assembled via `2.0–2.5 s` crossfades from the **user-approved 4-track Mixkit library** (`#21`, `#127`, `#587`, `#614` — 12 labeled situational cues in [MUSIC_LIBRARY.md](MUSIC_LIBRARY.md) — normalized to `-35.0 LUFS` pre-duck, presence-carved EQ, strongly sidechain-ducked beneath speech so narration stays crisp on phone speakers) plus optional sparse CC0 one-shot SFX in measured breath pauses. **Do not** use synthetic white/pink/brown-noise ambient beds, wind-hiss loops, or rejected tracks (`#184`, `#205`, `#525`). Never copy or reconstruct copyrighted film or devotional-song melodies. See [POST_PRODUCTION_STANDARD.md](POST_PRODUCTION_STANDARD.md).

Proposed master: portrait 1080×1920 at 24 fps. Check Malayalam conjunct rendering, captions against faces and platform controls, the last word of every audio segment and the first/middle/last frames of every animated asset. A separate 16:9 thumbnail crop is an optional companion export; the portrait cover is primary. Do not imply estimated timecodes are aligned subtitles.

## Practical next production sequence

Begin with S01E01 as the pilot, because the release order is established and a character reference already exists. Check the selected source passage, read the Malayalam aloud, audition the names, generate a voice sample, and measure it. Confirm required Ekalavya hand states and Drona/Arjuna references, then test one still and one motion pass with quiet melodic background music. Use the result to revise the actual edit budget before batching the season.

In parallel, research the especially uncertain Shaiva/regional episodes and decide new EXP iconography. Written drafts do not need to wait for every image to finish. Final production locks do depend on the sources, language and assets actually used.

Each Season 2–8 episode additionally provides `PARTS.md` plus standalone `parts/part-a.md`..`part-e.md` and `parts/PART_X_TAGGED.txt` recording sheets so each sub-episode can be recorded, timed and released independently (or assembled into a longer episode).

A three-per-week proposal would occupy about 4 weeks for Season 1 (12 episodes) and about 79 weeks for Seasons 2–8 if released one part per slot (236 parts), or fewer weeks at a higher part cadence once measured throughput is known. Neither is scheduled. A reliable buffer and measured pilot throughput must precede choosing calendar dates. No upload or release action has been performed.
