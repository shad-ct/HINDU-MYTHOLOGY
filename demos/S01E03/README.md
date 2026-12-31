# Enhanced effects cut — current delivery

The enhanced exports apply varied camera pushes/pulls and drift, layered moving dust/light, quarter-second dissolves, a restrained cinematic grade and a cooler aftermath. Generated Sound wind/cloth/equipment ambience is ducked under the unchanged narration timing. Original recordings and the initial exports below are preserved.

- [Enhanced captioned video](exports/S01E03-effects-captioned.mp4)
- [Enhanced video without captions](exports/S01E03-effects-clean.mp4)
- [Effects manifest](source/effects-manifest.json) and [sound brief](source/effects-sound-prompt.txt)
- Rebuild: `python3 tools/build_episode_effects.py demos/S01E03` after the base episode assets exist. This is the battlefield treatment; future episodes require effects appropriate to their actual scenes.

This preference applies to Episode 3 and future videos only. It does not change the AI origin of the artwork or guarantee removal of platform labels. Audio perception is unavailable in this session; technical duration/decoding/level checks can be completed, but the generated sound-effects take has not been subjectively auditioned.

---

# S01E03 — ചക്രവ്യൂഹത്തിനുള്ളിൽ ഒറ്റപ്പെട്ട അഭിമന്യു

Audio-first episode made around the supplied Google AI Studio recording, `Generated Audio December 31, 2026 - 10_44AM.wav`.

- Portrait 1080 × 1920 at 24 fps. The 61.81-second narration is retained in full at its original speed; picture ends at 61.833 seconds to complete the last frame.
- Six cinematic scene stills generated with the built-in image_gen tool from existing Abhimanyu, Yudhishthira and Jayadratha identity references. The edit uses subtle camera movement, with no generated character-action footage.
- The initial base cut has no added music or sound effects. The enhanced cut above adds the separate effects stem; the original narration WAV remains preserved unchanged.
- Malayalam captions retain the supplied script. Phrase timings follow detected waveform pauses; speech-recognition output is an unreliable reference and is not caption text or proof of word-level alignment. A fluent listening review can refine individual boundaries.

## Files

- [Captioned video](exports/S01E03-captioned.mp4)
- [Clean video with narration](exports/S01E03-clean.mp4)
- [SRT subtitles](exports/S01E03-captions-ml.srt) and [VTT subtitles](exports/S01E03-captions-ml.vtt)
- [Portrait cover](exports/S01E03-cover.jpg)
- [Silent picture master](exports/S01E03-picture-master.mp4)
- [Scene prompts and reference paths](source/image-prompts.json)
- [Measured timeline](source/timeline.json) and [caption timings](source/captions.json)
- [Enhanced validation report](review/validation-effects.json)

## Rebuild

Run `python3 demos/S01E03/source/build_episode.py` from the project root. Requires Python 3, Pillow with Malayalam shaping, FFmpeg/libass and installed Noto Malayalam fonts. Existing valid scene clips are reused. The build waits up to ten minutes for any missing scene asset while image generation finishes.

The artwork uses the existing project identities for this requested cut; it does not change the review status of the full character library. The empty chariot is a symbolic closing composition, not a literal reconstruction of the battle. No attack impact, visible injury or corpse is shown. Arjuna and Ghatotkacha are mentioned in narration without an additional character render.
