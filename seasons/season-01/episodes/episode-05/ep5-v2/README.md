# S01E05 v2 — ദ്രോണാചാര്യർ

**Status:** Complete, verified, and staged in root [finish/](../../../../finish/README.md) as `s01ep05.mp4` and `s01ep05-cover.jpg`. Earlier `production/` build remains preserved separately; original `2_47PM` recording WAV is untouched (SHA-256 verified).

## Exports
- `exports/S01E05-v2-captioned.mp4` — `1080×1920`, 24 fps, `1604` frames, `66.83 s`, `119M`, stereo AAC `48 kHz` (`-16.1 LUFS` / `-3.8 dBFS`), signature Ep 3/4 `കഥാനേരം` branding + animated Malayalam captions
- `exports/S01E05-v2-clean.mp4` — branded, no captions (`119M`)
- `exports/S01E05-v2-picture-master.mp4` — unbranded, uncaptioned animated master (`229M`)
- `exports/S01E05-v2-captions-ml.srt` & `exports/S01E05-v2-captions-ml.vtt` — verified verbatim against `../AUDIO_TAGGED.txt`
- `exports/S01E05-v2-cover.jpg` — `1080×1920`, `562K`, graded poster cover with crisp daytime top scrim + hairline

## Treatment applied
- **Branding:** `assets/branding-overlay.png` matching S01E03/S01E04 (`കഥാനേരം` in `NotoSansMalayalam-Bold`, `S01 / E05` in `DejaVuSans`, gold hairline, `ദ്രോണാചാര്യർ` footer, stronger daytime scrim + soft shadow, faded in/out with picture).
- **Character & environmental animation (`cv2.remap`):** Emotional chest breathing, head tilts/nods/recoils, Krishna hand gesture & peacock feather, Yudhishthira trembling raised hand, Drona weakening/sagging bow grip, Bhima shout energy, Dhrishtadyumna stride gait bob & crimson flame-motif cape, galloping horses, distant elephant Ashwatthama sway/trunk bob, billowing shawls/hair/tassels/battle flags, `SH04b` glistening tear highlights, `SH05b` lowered-sword glint, and `SH06` flickering camp lamp (`(0.7354, 0.2051)`).
- **Atmosphere & LUTs:** Volumetric sun shafts, multi-octave rolling dust/mist, 3-layer parallax dust/ash particles, soft optical highlight bloom, organic 35mm grain, and progressive 6-LUT grade (`golden_ochre` → `moral_split` → `cold_grief` → `still_amber` → `twilight_slate` → `epilogue_night`).
- **Transitions:** `dust_dissolve` (`SH01→02`), `whip_dissolve` (`SH02→03`), `shadow_dip` (`SH03→04a`), `sharp_cut` (`SH04a→04b`), `soft_dissolve` (`SH04b→05a`), `mist_dissolve` (`SH05a→05b`), `fade_through_black` (`SH05b→06`).
- **Audio:** Untouched `2_47PM` WAV (`65.95 s`), S01E03 Kurukshetra wind/cloth bed (bow snap excluded, dropping to `0.18` stillness at `43.1 s`), 18 real CC0 SFX cues in `review/CREDITS-sfx.txt`, sidechain-ducked stereo `48 kHz` calibrated to **`-16.1 LUFS`, TP `-3.8 dBFS`**.

## Verification & rebuild
- Validation report: `review/v2-validation.json` (0 decode errors, mono-fold identical `-16.1 LUFS` / `-3.8 dBFS`)
- Checksums: `review/v2-SHA256SUMS.txt`
- Visual QA: `review/v2-contact-sheet.jpg`, `review/qa-*.png`, `review/qa-tr_*.png`
- Waveform proofs: `review/sfx-proof/*.png`
- Rebuild: `python3 source/build_v2.py --workers 4`
- Note: Caption phrase timings were DTW-mapped from the earlier recording and refined against measured `2_47PM` breath pauses; a final human listening pass is still recommended.
