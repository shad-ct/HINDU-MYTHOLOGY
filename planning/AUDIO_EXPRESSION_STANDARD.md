# Audio script convention — explicit user preference

## Required order: send the tagged script before making the video

The user explicitly requires **audio-tagged script first, video and supporting visual generation afterward**. Send the complete copy-ready tagged script in chat before starting a new narrated episode or trailer render. Use the user's actual AI Studio recording to establish duration, then build and retime the video and captions. Do not default to making a music-only trailer and supplying narration afterward. An explicitly requested exception or a recording already provided by the user can satisfy the relevant step without another permission question. This is a production order, not a new approval gate.

The user requires **copy-ready Malayalam narration with inline English angle-bracket expression tags**, for example `<chuckle>`, `<softly>`, `<pause>`, `<solemn>`. This is the default whenever an audio script is requested. Do not substitute square-bracket Malayalam directions or a separate direction sheet for the requested tagged script.

- Put tags directly before the phrase or pause they affect, within the narration paragraph.
- Preserve the Malayalam spoken words. Tags are performance instructions, never spoken dialogue.
- Choose emotions that suit the actual scene. `<chuckle>` illustrates syntax; use it only when a laugh fits the story. Do not add laughter to grief, injury or solemn passages.
- Keep cues sparse and readable. Use short English tags consistently; no closing tags are needed.
- `AUDIO.md` section 2 is the primary expressive copy. `AUDIO_CLEAN.md` remains the untagged companion for recording and subtitle text.
- Keep scene timing and detailed production instructions outside the copy block. A tagged script is not proof of recorded emotion or measured timing.

These tags are the user's authoring convention, not a claim of universal Google AI Studio command support. Keep the requested format; if a selected voice reads a tag aloud, use the untagged companion with performance directions in the instruction field for that recording.

The generator in `tools/build_episode_packages.py` must preserve this convention for future episode generation. Existing episode spoken text must remain unchanged when adding tags.
