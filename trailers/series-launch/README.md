**Current narrated version:** [Watch with your supplied recording](exports/Kathaneram-series-trailer-narrated.mp4) · [Narration captions](exports/captions-narrated-ml.srt). The full 33.21-second recording is preserved at its original speed, with a short visual tail. Captions use estimated phrase boundaries guided by waveform pauses. Rebuild with `python3 trailers/series-launch/source/build_narrated_trailer.py`. The original music-only trailer below is retained for comparison.

**Future workflow:** tagged script in chat first → user’s AI Studio recording → video and supporting visuals. No music-only first pass by default.

# കഥാനേരം — series launch trailer

A 45-second portrait, music-led teaser covering all eight planned story collections. New cinematic stills, optical camera pushes, animated Malayalam title overlays, a five-second closing montage and a designed series title reveal. The characters do not speak or perform generated body animation. The complete trailer is self-contained without narration.

- [Watch the trailer](exports/Kathaneram-series-trailer.mp4)
- [Portrait cover](exports/cover-portrait.jpg) · [Landscape thumbnail](exports/thumbnail-landscape.jpg)
- [On-screen Malayalam titles (SRT)](exports/titles-ml.srt)
- [Optional expression-tagged Malayalam narration](source/AUDIO_TAGGED.txt) · [AI Studio handoff](source/AI_STUDIO_HANDOFF.md)
- [YouTube title, description and comment](source/PUBLISHING.md)
- [Eight-world artwork board](review/artwork-board.jpg)
- [Saved prompts and reference subjects](source/image-prompts.json) · [Timeline](source/timeline.json)

## Editorial design

0–3s: three short hooks over Ekalavya. 3–35s: eight story worlds, four seconds each. 35–40s: faster eight-image montage. 40–45s: series title, invitation and a quiet finish. The collections are editorial groups, not a single chronological account.

The trailer shows Karna, Shiva, Krishna, Rama, Durga, Ganesha, Vishnu and a symbolic Kerala folklore hillside. Ganesha represents the shared Ganesha/Kartikeya collection; it does not imply Kartikeya is depicted in that shot. The folklore figure is seen from behind without inventing an approved face. The new Durga and Ganesha images are trailer concept proposals based on written designs; no character approval or reference-library completion is inferred.

## Rebuild

Run `python3 trailers/series-launch/source/build_trailer.py`. Requires Python 3, Pillow with Malayalam shaping, local Noto Malayalam fonts, and FFmpeg/libx264. Rendering uses only saved local artwork and score. Delete `review/clip-*.mp4` caches after changing images, typography or timing. The main export is H.264/AAC, 1080×1920 at 24 fps, 48 kHz audio.

## Provenance and status

Eight original stills: built-in image_gen, using existing character sheets where available and written design anchors elsewhere. Opening Ekalavya image: existing local pilot asset. Score: new original instrumental generated with Sound, saved with its continuation locally. Malayalam graphic typography was added after generation using Noto fonts. No external music, film shots, actor likenesses or television costumes were used as inputs.

The current version has no new narrator voice. The optional narration follows the project's inline `<expression>` convention and is ready for the user's AI Studio workflow. Its recording and speech alignment are pending. Story detail and character identities remain subject to the project's source and visual review. Nothing has been published, scheduled or assigned a release date.
