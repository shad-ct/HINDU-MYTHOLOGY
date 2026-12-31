# Episode 1 demo — ഏകലവ്യൻ

**Current narrated delivery:** [Watch the updated video](exports/S01E01-narrated.mp4) · [Retimed subtitles](exports/captions-ml-narrated.srt). Runtime 67.71 seconds. Uses your provided AI Studio recording, with shortened silences and pitch-preserving 1.10× speed. Scene changes and captions follow detected pauses and estimated sentence timing; music is lowered and ducked under the voice. The original 60-second music-only demo is retained below for reference.

Rebuild the current delivery with `python3 demos/S01E01/source/render_narrated.py`. Saved timing data means no speech model is needed to rebuild. Details: `source/timeline-narrated.json`, `source/captions-narrated.json`, and `review/validation-narrated.json`.

A 60-second portrait cinematic animatic for **കഥാനേരം**, season 1 episode 1. Six newly generated stills use the existing Ekalavya, Drona and Arjuna sheets as visual references. Slow camera pushes, dip transitions, Malayalam captions and an original instrumental score establish the intended episode style. This is a demo made from moving stills; character action and lip-sync are not animated.

## Open

- [Watch the music-and-caption demo](exports/S01E01-demo.mp4)
- [Silent picture master, without subtitles](exports/S01E01-picture-master.mp4)
- [Portrait cover](exports/cover-portrait.jpg) · [Landscape thumbnail](exports/thumbnail-landscape.jpg)
- [Malayalam SRT captions](exports/captions-ml.srt) · [Six-scene storyboard](review/storyboard.jpg)
- [Google AI Studio instructions](source/AI_STUDIO_HANDOFF.md) · [Expression-tagged Malayalam narration](source/narration-expressive-ml.txt) · [Clean companion](source/narration-ml.txt)
- [Publishing copy](source/publishing-copy.md) · [Image prompts and references](source/image-prompts.json)

## Rebuild

Requires Python 3, Pillow with Malayalam text shaping, FFmpeg with libass/libx264, and Noto Sans/Serif Malayalam fonts. No npm dependencies or API credentials are required for rebuilding from these saved assets.

```sh
python3 demos/S01E01/source/build_demo.py
```

Edit [timeline.json](source/timeline.json) and the renderer for timing/layout changes. Remove cached `review/scene-*.mp4` files after changing scene durations or image/branding assets. The original generated images remain in `assets/shot-01.png` through `shot-06.png`. The separate WAV and continuation file in `audio/` preserve the original Sound generation; they are not narration.

## Status and provenance

The existing episode draft supplied all narration. The demo expands its provisional 48-second board to 60 seconds for reading. Captions use provisional sentence timings until actual AI Studio narration is recorded. No narration was generated, no new voice was saved, and nothing was published. The selected images are draft visual proposals, not newly approved series character identities. The character review records and source episode documents are unchanged.

Imagery: built-in image_gen, prompted with the local character sheets. Instrumental score: Sound, original 60-second generation. Malayalam lettering: local Noto fonts, typeset after generation. Existing source notes: [episode sources](../../seasons/season-01/episodes/episode-01/SOURCES.md). The source review and fluent Malayalam performance review remain open; this demo does not imply a new source audit.

The injury is not depicted. The right-thumb area is covered in the aftermath shot; the final portrait keeps the hand outside the frame. No dog or invented dialogue is included.
