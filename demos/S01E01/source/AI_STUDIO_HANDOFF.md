**Recording received and integrated:** The current video is `../exports/S01E01-narrated.mp4`, using your edited recording. Its current retimed timeline and captions are in `timeline-narrated.json` and `captions-narrated.json`. The original 60-second handoff below is retained as reference.

# S01E01 — Google AI Studio narration handoff

Demo adaptation: **ഏകലവ്യൻ — കഴിവിന് ചോദിച്ച വില**. One narrator; Malayalam only. No Sound narrator voice was saved or generated.

## Ready to paste

Primary audio script: copy [narration-expressive-ml.txt](narration-expressive-ml.txt), which uses the requested inline `<expression>` tags. The untagged companion is [narration-ml.txt](narration-ml.txt). Delivery cues: [narration-directions-ml.md](narration-directions-ml.md). Tags guide performance; do not speak their names. Keep Markdown headings and the separate direction paragraph out of spoken content. If the selected voice reads tags aloud, use the untagged companion and the direction field for that recording.

Direction field:

> Speak natural Kerala Malayalam for an adult audience. Warm, intimate cinematic storyteller. Clear consonants, restrained emotion. Read the supplied Malayalam exactly; no introductions, additions, sound effects or music. Begin with quiet curiosity, soften through the practice scene, introduce unease when the teacher arrives, lower the voice at the sacrifice, and let the final question linger. Pronounce ഏകലവ്യൻ, ദ്രോണർ, അർജുനൻ and കർണ്ണൻ clearly. Preserve natural pauses and the final syllable. Do not rush to meet a duration.

Audition the opening paragraph first. Listen for name pronunciation and natural Malayalam phrasing. Select the voice after listening; no AI Studio voice or model is selected in this package. Save the successful whole-episode recording as `audio/narration-ai-studio.wav`.

## Picture timing

The current demo is 60 seconds at 1080 × 1920, 24 fps. Scene boundaries are 0, 10, 19, 30, 40, 50 and 60 seconds. Subtitle cues are **reading estimates**, not speech-aligned timings. The original source package's 48-second estimate has been expanded for this caption-led demo.

Measure the recorded voice first. Adjust `timeline.json` scene durations and caption cues to match actual speech; delete the six `review/scene-*.mp4` caches after changing scene durations. The supplied rebuild currently exports a fixed 60-second demo; if narration needs another runtime, update its 60-second trim/mix limits and extend or shorten the original score by editing, without speeding the voice. For a direct 60-second replacement:

```sh
python3 demos/S01E01/source/build_demo.py --voice '/absolute/path/to/narration-ai-studio.wav'
```

This outputs `exports/S01E01-narrated.mp4`. It rejects recordings longer than 60 seconds, but does not automatically align captions or identify speech content. Check the entire ending and retime first if the recording does not fit. The silent picture master has no captions or soundtrack, so it can also be imported into your preferred video editor with the original score and SRT.

## Demo review

Check Malayalam fluency, source interpretation, voice performance, hand continuity, captions at phone size and music balance before a public release. No source document or character design is marked approved by this demo. The later shot keeps the right thumb covered; the sacrifice is entirely offscreen. No dog scene is used.
