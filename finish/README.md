# കഥാനേരം — Finished Videos & Thumbnails Catalog (`finish/`)

> **Agent instruction (mandatory for every future completed episode):** Whenever a new narrated episode is completed and verified, **copy** (do not move/delete originals) its final branded, captioned video as `sXXepYY.mp4` and its cover image as `sXXepYY-cover.jpg` (plus `sXXepYY-thumbnail-landscape.jpg` if produced) into this folder, then append/update its entry below with file specs, title, description, hashtags, pinned comment, and source path. **Do not** stage silent previews (e.g. provisional `S01E06`–`S01E12` silent renders) here.
>
> **Audio standard from `s02ep02` onward (2027-01-01):** Score each scene/act using the **user-approved 4-track epic Mixkit library** (`#21`, `#127`, `#587`, `#614` — 12 labeled situational cues in [planning/MUSIC_LIBRARY.md](../planning/MUSIC_LIBRARY.md), `2.0–2.5 s` crossfades, `-35.0 LUFS` pre-duck, presence-carved EQ, strongly sidechain-ducked beneath narration) + optional sparse CC0 one-shot SFX in pauses — **never** synthetic white/pink/brown-noise beds, wind-hiss loops, or rejected tracks (`#184`/`#205`/`#525`). Earlier entries below remain accurate records of what was delivered.

All files in `finish/` are copies; original exports, masters, stems, and recordings remain preserved in their episode/demo/trailer folders or archived in **GitHub Releases**. To save local disk space, completed older episodes (`trailer-series-launch`, `s01ep01`–`s01ep04`) are pruned locally after SHA-256 verification and remain directly downloadable or restorable anytime — see [`planning/GITHUB_STORAGE.md`](../planning/GITHUB_STORAGE.md) (`python3 tools/archive_to_github.py restore --tag <tag>` or `gh release download <tag> -p '<tag>.mp4' -D finish/`). Currently kept locally in `finish/`: `s01ep05`, `s02ep01-a/b/c`, `s02ep02-a/b/c`, and the newly completed `s02ep03-a/b/c` multipart releases (`s02ep01-*`, `s02ep02-*`, and `s02ep03-*` pending GitHub Release archival and commit).

---

## Summary Table

| ID | Video file | Thumbnail file(s) | Specs | Title |
| --- | --- | --- | --- | --- |
| `trailer` | `trailer-series-launch.mp4` | `trailer-series-launch-cover.jpg`, `trailer-series-launch-thumbnail-landscape.jpg` | 1080×1920, 24 fps, 34.00 s, 16M, AAC mono 48 kHz, -18.0 LUFS / -1.9 dBFS | കഥാനേരം \| കഥകൾക്കപ്പുറം... \| ട്രെയിലർ |
| `s01ep01` | `s01ep01.mp4` | `s01ep01-cover.jpg`, `s01ep01-thumbnail-landscape.jpg` | 1080×1920, 24 fps, 67.71 s, 28M, AAC mono 48 kHz, -18.0 LUFS / -1.9 dBFS | ഏകലവ്യന്റെ കഴിവിന് ചോദിച്ച വില |
| `s01ep02` | `s01ep02.mp4` | `s01ep02-cover.jpg` | 1080×1920, 24 fps, 72.21 s, 21M, AAC mono 48 kHz, -16.7 LUFS / -0.7 dBFS | കർണ്ണൻ സ്വന്തം സംരക്ഷണം ദാനം ചെയ്തപ്പോൾ |
| `s01ep03` | `s01ep03.mp4` | `s01ep03-cover.jpg` | 1080×1920, 24 fps, 61.83 s, 21M, AAC mono 48 kHz, -20.3 LUFS / -2.1 dBFS | ചക്രവ്യൂഹത്തിനുള്ളിൽ ഒറ്റപ്പെട്ട അഭിമന്യു |
| `s01ep04` | `s01ep04.mp4` | `s01ep04-cover.jpg` | 1080×1920, 24 fps, 75.96 s, 39M, AAC stereo 48 kHz, -16.3 LUFS / -3.7 dBFS | അർജുനനുവേണ്ടി കരുതിയ ആയുധം ആരെ വീഴ്ത്തി? |
| `s01ep05` | `s01ep05.mp4` | `s01ep05-cover.jpg` | 1080×1920, 24 fps, 66.83 s, 119M, AAC stereo 48 kHz, -16.1 LUFS / -3.8 dBFS | ദ്രോണർ കേട്ടത് സത്യത്തിന്റെ ഏത് ഭാഗം? |
| `s02ep01-a` | `s02ep01-a.mp4` | `s02ep01-a-cover.jpg` | 1080×1920, 24 fps, 164.50 s, 112.2 MiB, AAC stereo 48 kHz, -16.1 LUFS / -3.3 dBFS | മാർക്കണ്ഡേയൻ — ഭാഗം A: മൃകണ്ഡുവിന്റെ പ്രാർത്ഥനയും ഒരു അദൃശ്യദുഃഖവും |
| `s02ep01-b` | `s02ep01-b.mp4` | `s02ep01-b-cover.jpg` | 1080×1920, 24 fps, 145.75 s, 94.0 MiB, AAC stereo 48 kHz, -16.1 LUFS / -3.6 dBFS | മാർക്കണ്ഡേയൻ — ഭാഗം B: സത്യം അറിഞ്ഞ ബാലനും യമന്റെ വരവും |
| `s02ep01-c` | `s02ep01-c.mp4` | `s02ep01-c-cover.jpg` | 1080×1920, 24 fps, 149.00 s, 105.2 MiB, AAC stereo 48 kHz, -16.1 LUFS / -3.1 dBFS | മാർക്കണ്ഡേയൻ — ഭാഗം C: കാലാന്തകന്റെ സംരക്ഷണവും നിലയ്ക്കാത്ത വിളക്കും |
| `s02ep02-a` | `s02ep02-a.mp4` | `s02ep02-a-cover.jpg` | 1080×1920, 24 fps, 167.50 s, 112.6 MiB, AAC stereo 48 kHz, -16.1 LUFS / -3.5 dBFS | വൃകാസുരൻ — ഭാഗം A: നാരദന്റെ വഴികാട്ടലും കേദാരത്തിലെ തപസ്സും |
| `s02ep02-b` | `s02ep02-b.mp4` | `s02ep02-b-cover.jpg` | 1080×1920, 24 fps, 158.21 s, 108.6 MiB, AAC stereo 48 kHz, -16.0 LUFS / -3.4 dBFS | വൃകാസുരൻ — ഭാഗം B: വരദാതാവിനെ പിന്തുടർന്ന അസുരനും ബ്രഹ്മചാരിയും |
| `s02ep02-c` | `s02ep02-c.mp4` | `s02ep02-c-cover.jpg` | 1080×1920, 24 fps, 170.83 s, 113.8 MiB, AAC stereo 48 kHz, -16.1 LUFS / -3.0 dBFS | വൃകാസുരൻ — ഭാഗം C: ഒരു സംശയത്തിന്റെ ശക്തിയും വേറിട്ട വഴിയും |
| `s02ep03-a` | `s02ep03-a.mp4` | `s02ep03-a-cover.jpg` | 1080×1920, 24 fps, 169.00 s, 120.9 MiB, AAC stereo 48 kHz, -16.0 LUFS / -3.9 dBFS | നീലകണ്ഠൻ — ഭാഗം A: ക്ഷീണിച്ച ദേവലോകവും കടലിലെ ഒരുമയും |
| `s02ep03-b` | `s02ep03-b.mp4` | `s02ep03-b-cover.jpg` | 1080×1920, 24 fps, 153.00 s, 113.3 MiB, AAC stereo 48 kHz, -16.1 LUFS / -3.5 dBFS | നീലകണ്ഠൻ — ഭാഗം B: ഹാലാഹലത്തിന്റെ കാർമേഘവും പാർവതിയുടെ സമ്മതവും |
| `s02ep03-c` | `s02ep03-c.mp4` | `s02ep03-c-cover.jpg` | 1080×1920, 24 fps, 150.00 s, 125.9 MiB, AAC stereo 48 kHz, -16.1 LUFS / -2.9 dBFS | നീലകണ്ഠൻ — ഭാഗം C: വിഷത്തിൽനിന്ന് അമൃതത്തിലേക്കുള്ള പാലം |

---

## `trailer-series-launch` — Series Launch Trailer

- **Video file:** `trailer-series-launch.mp4`
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `34.00 s`, `16M`, AAC mono `48 kHz`, `-18.0 LUFS` integrated, `-1.9 dBFS` true peak
- **Thumbnail file(s):**
  - `trailer-series-launch-cover.jpg` — `1080×1920`, `537K`
  - `trailer-series-launch-thumbnail-landscape.jpg` — `1920×1080`, `505K`
- **Source export:** `trailers/series-launch/exports/Kathaneram-series-trailer-narrated.mp4`
- **Title:** കഥാനേരം | കഥകൾക്കപ്പുറം... | ട്രെയിലർ
- **Description:**

```text
ത്യാഗം. ഭക്തി. സ്നേഹം. ധർമ്മം. ശക്തി. ജ്ഞാനം. സംരക്ഷണം. അന്വേഷണം.

മഹാഭാരതവും രാമായണവും പുരാണകഥകളും നാട്ടുപാരമ്പര്യങ്ങളും — മലയാളത്തിൽ, പുതിയൊരു കാഴ്ചയിൽ.

കഥാനേരം. ഉടൻ വരുന്നു.
പുതിയ കഥകൾക്കായി സബ്സ്ക്രൈബ് ചെയ്യൂ.

വിവിധ ഗ്രന്ഥങ്ങളിലും പാരമ്പര്യങ്ങളിലും കഥാവിവരങ്ങൾ മാറാം.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #പുരാണകഥകൾ #മഹാഭാരതം #രാമായണം #Shorts`
- **Pinned comment:** നിങ്ങൾ ആദ്യം കേൾക്കാൻ ആഗ്രഹിക്കുന്ന കഥ ഏതാണ്?

---

## `s01ep01` — ഏകലവ്യൻ

- **Video file:** `s01ep01.mp4`
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `67.71 s`, `28M`, AAC mono `48 kHz`, `-18.0 LUFS` integrated, `-1.9 dBFS` true peak
- **Thumbnail file(s):**
  - `s01ep01-cover.jpg` — `1080×1920`, `548K`
  - `s01ep01-thumbnail-landscape.jpg` — `1920×1080`, `401K`
- **Source export:** `demos/S01E01/exports/S01E01-narrated.mp4` *(kept unchanged per project standard)*
- **Title:** ഏകലവ്യന്റെ കഴിവിന് ചോദിച്ച വില
- **Alternate title:** ഏകലവ്യൻ: ഈ തീരുമാനത്തിന് പിന്നിലെ കഥ
- **Cover headline:** കഴിവിന് ചോദിച്ച വില
- **Description:**

```text
ഒരു വില്ലാളിയുടെ ഏറ്റവും വലിയ കഴിവിന് ഗുരു ചോദിച്ച വില, അവന്റെ വലതുകൈയിലെ പെരുവിരലായിരുന്നു. ആ യുവാവാണ് ഏകലവ്യൻ.

ഗുരുദക്ഷിണയായി ദ്രോണർ ആവശ്യപ്പെട്ടത് വലതു പെരുവിരൽ. ഏകലവ്യൻ അത് നൽകി. കഴിവിന്റെ ആഘോഷം നിറഞ്ഞിരുന്ന കാട്ടിൽ നിശ്ശബ്ദത ശേഷിച്ചു.

കഥാനേരം — മഹാഭാരതം — യുദ്ധത്തിന് പിന്നിലെ കഥകൾ. വിവിധ പാഠങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിവരങ്ങൾ മാറാം. ഈ അവതരണത്തിന്റെ പാഠാധാരവും വ്യത്യാസങ്ങളും നിർമ്മാണക്കുറിപ്പുകളിൽ രേഖപ്പെടുത്തിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #ഏകലവ്യൻ`
- **Pinned comment:** ഏകലവ്യൻ എന്ന കഥയിലെ ഏത് തീരുമാനമാണ് നിങ്ങളെ ഏറ്റവും ചിന്തിപ്പിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s01ep02` — കർണ്ണൻ

- **Video file:** `s01ep02.mp4`
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `72.21 s`, `21M`, AAC mono `48 kHz`, `-16.7 LUFS` integrated, `-0.7 dBFS` true peak
- **Thumbnail file(s):**
  - `s01ep02-cover.jpg` — `1080×1920`, `568K`
- **Source export:** `demos/S01E02/exports/S01E02-captioned.mp4` *(kept unchanged per project standard)*
- **Title:** കർണ്ണൻ സ്വന്തം സംരക്ഷണം ദാനം ചെയ്തപ്പോൾ
- **Alternate title:** കർണ്ണൻ: ഈ തീരുമാനത്തിന് പിന്നിലെ കഥ
- **Cover headline:** കവചം പോലും ദാനം!
- **Description:**

```text
തന്നെ രക്ഷിക്കുന്ന കവചം ചോദിച്ചാൽ ആരെങ്കിലും അത് ദാനം ചെയ്യുമോ? കർണ്ണൻ നൽകി. അപകടം അറിയാതെയായിരുന്നില്ല ആ തീരുമാനം.

പകരമായി ഇന്ദ്രൻ വാസവീശക്തി നൽകി. അതിശക്തമായ ആയുധം. പക്ഷേ ഒരേയൊരു പ്രയോഗം മാത്രം. അർജുനനെതിരേ ഉപയോഗിക്കാനാണ് കർണ്ണൻ അത് കരുതിവച്ചത്.

കഥാനേരം — മഹാഭാരതം — യുദ്ധത്തിന് പിന്നിലെ കഥകൾ. വിവിധ പാഠങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിവരങ്ങൾ മാറാം. ഈ അവതരണത്തിന്റെ പാഠാധാരവും വ്യത്യാസങ്ങളും നിർമ്മാണക്കുറിപ്പുകളിൽ രേഖപ്പെടുത്തിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #കർണ്ണൻ`
- **Pinned comment:** കർണ്ണൻ എന്ന കഥയിലെ ഏത് തീരുമാനമാണ് നിങ്ങളെ ഏറ്റവും ചിന്തിപ്പിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s01ep03` — അഭിമന്യു

- **Video file:** `s01ep03.mp4`
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `61.83 s`, `21M`, AAC mono `48 kHz`, `-20.3 LUFS` integrated, `-2.1 dBFS` true peak
- **Thumbnail file(s):**
  - `s01ep03-cover.jpg` — `1080×1920`, `561K`
- **Source export:** `demos/S01E03/exports/S01E03-effects-captioned.mp4`
- **Title:** ചക്രവ്യൂഹത്തിനുള്ളിൽ ഒറ്റപ്പെട്ട അഭിമന്യു
- **Alternate title:** അഭിമന്യു: ഈ തീരുമാനത്തിന് പിന്നിലെ കഥ
- **Cover headline:** തിരിച്ചുവരാനുള്ള വഴി?
- **Description:**

```text
അകത്തേക്ക് കടക്കാനുള്ള വഴി അവനറിയാമായിരുന്നു. പക്ഷേ പുറത്തുവരാനുള്ള വഴി അറിയില്ലെന്ന് അവൻ പറഞ്ഞിരുന്നു. എന്നിട്ടും അഭിമന്യു ചക്രവ്യൂഹത്തിലേക്ക് കയറി.

അവന്റെ വില്ലും രഥവും തകർന്നു. ആയുധങ്ങൾ നഷ്ടപ്പെട്ടിട്ടും അവൻ ചെറുത്തുനിന്നു. ഒടുവിൽ കൂട്ടമായ ആക്രമണത്തിൽ ആ യുവവീരൻ കൊല്ലപ്പെട്ടു.

കഥാനേരം — മഹാഭാരതം — യുദ്ധത്തിന് പിന്നിലെ കഥകൾ. വിവിധ പാഠങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിവരങ്ങൾ മാറാം. ഈ അവതരണത്തിന്റെ പാഠാധാരവും വ്യത്യാസങ്ങളും നിർമ്മാണക്കുറിപ്പുകളിൽ രേഖപ്പെടുത്തിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #അഭിമന്യു`
- **Pinned comment:** അഭിമന്യു എന്ന കഥയിലെ ഏത് തീരുമാനമാണ് നിങ്ങളെ ഏറ്റവും ചിന്തിപ്പിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s01ep04` — ഘടോൽക്കചൻ

- **Video file:** `s01ep04.mp4`
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `75.96 s`, `39M`, AAC stereo `48 kHz`, `-16.3 LUFS` integrated, `-3.7 dBFS` true peak
- **Thumbnail file(s):**
  - `s01ep04-cover.jpg` — `1080×1920`, `510K`
- **Source export:** `seasons/season-01/episodes/episode-04/ep4-antigrvity/exports/S01E04-enhanced-captioned.mp4` *(v1 simple cut preserved separately in same folder)*
- **Title:** അർജുനനുവേണ്ടി കരുതിയ ആയുധം ആരെ വീഴ്ത്തി?
- **Alternate title:** ഘടോൽക്കചൻ: ഈ തീരുമാനത്തിന് പിന്നിലെ കഥ
- **Cover headline:** ഒറ്റ പ്രയോഗം. വലിയ വില.
- **Description:**

```text
അർജുനനുവേണ്ടി കരുതിയ ആയുധം, ഒടുവിൽ മറ്റൊരാളെ വീഴ്ത്തി. ആ മരണം കുരുക്ഷേത്രയുദ്ധത്തിന്റെ കണക്കുകൾ തന്നെ മാറ്റി.

ഘടോൽക്കചൻ വീണു. പാണ്ഡവരുടെ പക്ഷത്ത് വലിയൊരു ദുഃഖം. കൃഷ്ണൻ മറ്റൊരു ഫലവും കണ്ടു: അർജുനനെ കൊല്ലാൻ കരുതിയ ശക്തി ഇനി ഇല്ല.

കഥാനേരം — മഹാഭാരതം — യുദ്ധത്തിന് പിന്നിലെ കഥകൾ. വിവിധ പാഠങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിവരങ്ങൾ മാറാം. ഈ അവതരണത്തിന്റെ പാഠാധാരവും വ്യത്യാസങ്ങളും നിർമ്മാണക്കുറിപ്പുകളിൽ രേഖപ്പെടുത്തിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #ഘടോൽക്കചൻ`
- **Pinned comment:** ഘടോൽക്കചൻ എന്ന കഥയിലെ ഏത് തീരുമാനമാണ് നിങ്ങളെ ഏറ്റവും ചിന്തിപ്പിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s01ep05` — ദ്രോണാചാര്യർ

- **Video file:** `s01ep05.mp4`
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `1604` frames, `66.83 s`, `119M` (CRF 17 + organic 35mm grain), AAC stereo `48 kHz` (`199 kbps`), `-16.1 LUFS` integrated, `-3.8 dBFS` true peak (mono-fold identical)
- **Thumbnail file(s):**
  - `s01ep05-cover.jpg` — `1080×1920`, `562K`
- **Source export:** `seasons/season-01/episodes/episode-05/ep5-v2/exports/S01E05-v2-captioned.mp4` *(earlier `production/` build preserved separately; uses untouched `2_47PM` WAV)*
- **Branding & effects:** Signature Ep 3/4 `കഥാനേരം` header/footer (`S01 / E05`, `ദ്രോണാചാര്യർ`), localized `cv2.remap` character/cloth/flag/horse/elephant animation, 7 story-motivated transitions (dust-sweep, wind whip, shadow dip, sharp emotional cut, exhale dissolve, mist dissolve, fade-through-black), volumetric sunlight shafts, tear/sword glints, flickering camp lamp, progressive 6-LUT color arc, 18 CC0 SFX cues + act-shaped S01E03 wind bed, animated Malayalam captions (verified verbatim vs `AUDIO_TAGGED.txt`).
- **Title:** ദ്രോണർ കേട്ടത് സത്യത്തിന്റെ ഏത് ഭാഗം?
- **Alternate title:** ദ്രോണാചാര്യർ: ഈ തീരുമാനത്തിന് പിന്നിലെ കഥ
- **Cover headline:** ദ്രോണർ കേട്ടത് സത്യത്തിന്റെ ഏത് ഭാഗം?
- **Description:**

```text
അശ്വത്ഥാമാവ് മരിച്ചു. ആ വാക്കുകൾ കേട്ടപ്പോൾ ദ്രോണരുടെ ലോകം തകർന്നു. പക്ഷേ മരിച്ചത് അദ്ദേഹത്തിന്റെ മകനായിരുന്നില്ല. അതേ പേരുള്ള ആനയായിരുന്നു.

മകൻ പോയെന്ന ദുഃഖത്തിൽ ദ്രോണർ ആയുധം വച്ചു. പിന്നീട് ധൃഷ്ടദ്യുമ്നൻ അദ്ദേഹത്തെ വധിച്ചു. യുദ്ധതന്ത്രം ഫലിച്ചു; അതിന്റെ ധാർമ്മികഭാരം അവശേഷിച്ചു.

കഥാനേരം — മഹാഭാരതം — യുദ്ധത്തിന് പിന്നിലെ കഥകൾ. വിവിധ പാഠങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിവരങ്ങൾ മാറാം. ഈ അവതരണത്തിന്റെ പാഠാധാരവും വ്യത്യാസങ്ങളും നിർമ്മാണക്കുറിപ്പുകളിൽ രേഖപ്പെടുത്തിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #ദ്രോണാചാര്യർ`
- **Pinned comment:** ദ്രോണാചാര്യർ എന്ന കഥയിലെ ഏത് തീരുമാനമാണ് നിങ്ങളെ ഏറ്റവും ചിന്തിപ്പിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s02ep01-a` — മാർക്കണ്ഡേയൻ (ഭാഗം A: മൃകണ്ഡുവിന്റെ പ്രാർത്ഥന)

- **Video file:** `s02ep01-a.mp4` (`SHA-256: 440bb3f6b68a0072071c7452d16de2ba7ea374a8b3fadc03299b17a53125e65a`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `3948` frames, `164.50 s` (true narration `162.85 s`), `112.20 MiB` (`117,654,874` B / `113M`), AAC stereo `48 kHz` (`197 kbps`), `-16.1 LUFS` integrated, `LRA 3.8 LU`, `-3.3 dBFS` true peak (mono-fold identical, calibration `+5.9 dB`), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep01-a-cover.jpg` — `1080×1920`, `652K` (`667,504` B), `SHA-256: c2f1d836126b803026c741a56b4ea59c9b4c2bde6369e6e83935ef4967e0f5e5`
- **Source export:** `seasons/season-02/episodes/episode-01/ep1-build/part-a/exports/S02E01-A-captioned.mp4` *(cover: `S02E01-A-cover.jpg`; untouched pre-hook v0.2 AI Studio 24 kHz mono WAV preserved at `ep1-build/part-a/audio/recordings/S02E01-A-narration-original.wav`, SHA-256 `a431acc1…2ae4e1b`, losslessly upsampled to 48 kHz for mixing without modifying the header)*
- **Branding & effects:** Signature Ep 3/4/5 `കഥാനേരം` header/footer (`S02 / E01A`, `മൃകണ്ഡുവിന്റെ പ്രാർത്ഥന`), localized `cv2.remap` breathing/cloth/foliage/bell animation across `A-SH01`–`A-SH04`, 10 transitions (`soft_dissolve`, `light_dissolve`, `exhale_dissolve`, `divine_flash`, `shadow_dip`, `wind_sweep`), verified lamp-flame flicker glows + Shiva aura/crescent rays, progressive 6-LUT arc (`dusk_ashram`, `warm_birth`, `longing_shadow`, `divine_dawn`, `divine_gold`, `amber_worry`), original forest-ashram breeze ambience bed dynamically shaped to pause when the wind stops in `A07`, 16 CC0 1.0 SFX cues (14 unique files incl. `kit/riser.ogg` by BeaconStudio; see `ep1-build/part-a/review/CREDITS-sfx.txt`), animated Malayalam captions verified verbatim vs `AUDIO_TAGGED_RECORDED_V02.txt` (`41` cues, max `836.8 px` / `840 px`, max `3` lines, min `42 px`, `12` step-down cues, `0` overflow).
- **Audio version note:** Built on the supplied **pre-hook v0.2** recording (starts directly at the forest ashram description and closes on Marudvati's fear of the sixteenth year; does not include the v0.3 draft's opening hook or closing Part B cliffhanger).
- **Title:** മാർക്കണ്ഡേയൻ — ഭാഗം A: മൃകണ്ഡുവിന്റെ പ്രാർത്ഥനയും ഒരു അദൃശ്യദുഃഖവും
- **Base series title:** മാർക്കണ്ഡേയനെ തേടി യമൻ വന്നപ്പോൾ
- **Cover headline:** മാർക്കണ്ഡേയൻ — ഒരു അച്ഛന്റെയും അമ്മയുടെയും കഠിനമായ തിരഞ്ഞെടുപ്പ് (`ഭാഗം A / S02E01-A`)
- **Description:**

```text
മാർക്കണ്ഡേയനെ തേടി യമൻ വന്നപ്പോൾ (ഭാഗം A/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

പച്ചമരങ്ങളുടെ തണലും കൂവളത്തിലകളുടെ മണവും നിറഞ്ഞ ഒരു ശാന്തമായ കാട്ടാശ്രമത്തിലായിരുന്നു മൃകണ്ഡുമഹർഷിയും ഭാര്യ മരുദ്വതിയും ജീവിച്ചിരുന്നത്. എല്ലാ സായാഹ്നത്തിലും ശിലാലിംഗത്തിനുമുന്നിൽ അവർ ഒരു മൺവിളക്ക് കൊളുത്തും; കുട്ടികളുടെ ചിരി ദൂരെനിന്ന് കേൾക്കുമ്പോൾ മരുദ്വതിയുടെ കണ്ണുകൾ നിറയും. ശൈവഭക്തിപാരമ്പര്യത്തിലെ ഈ കഥ പ്രകാരം, വർഷങ്ങൾ നീണ്ട പ്രാർത്ഥനയ്ക്കൊടുവിൽ ശിവൻ പ്രത്യക്ഷപ്പെട്ട് അവർക്ക് മുന്നിൽ കഠിനമായ ഒരു തിരഞ്ഞെടുപ്പ് വച്ചു: അറിവും നന്മയുമില്ലാതെ ദീർഘകാലം ജീവിക്കുന്ന ഒരു മകനോ, അതോ വിവേകവും ഭക്തിയും നിറഞ്ഞ, എന്നാൽ കുറച്ചുകാലം മാത്രം ജീവിക്കുന്ന ഉത്തമനായ ഒരു മകനോ? അവർ രണ്ടാമത്തെ അനുഗ്രഹമാണ് സ്വീകരിച്ചത്.

മാസങ്ങൾക്കകം അവർക്ക് മാർക്കണ്ഡേയൻ എന്ന മകൻ പിറന്നു. അവൻ വേദങ്ങളും ധർമവും അതിവേഗം ഹൃദിസ്ഥമാക്കി; പക്ഷേ ഓരോ പിറന്നാളും കടന്നുപോകുമ്പോൾ, പല ഭക്തിപാരമ്പര്യങ്ങളും ആയുസ്സിന്റെ അതിരായി പറയുന്ന പതിനാറാം വയസ്സിന്റെ ഭയം ആ അമ്മയെ നിശ്ശബ്ദമായി ഉലച്ചുകൊണ്ടിരുന്നു.

ഈ ഭാഗം റെക്കോർഡ് ചെയ്ത v0.2 (പ്രീ-ഹുക്ക്) ശബ്ദരേഖ അടിസ്ഥാനമാക്കിയാണ് തയ്യാറാക്കിയത്; v0.3 എഴുത്ത് ഡ്രാഫ്റ്റിലെ ഓപ്പണിംഗ് ഹുക്കും അവസാന ക്ലിഫ്ഹാംഗറും ഇതിൽ ഉൾപ്പെടുത്തിയിട്ടില്ല.

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #മാർക്കണ്ഡേയൻ`
- **Pinned comment:** മാർക്കണ്ഡേയൻ എന്ന കഥയിലെ ഏത് ഉപകഥയോ കഥാപാത്രത്തിന്റെ തീരുമാനമോ ആണ് നിങ്ങൾ ആദ്യമായി ശ്രദ്ധിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s02ep01-b` — മാർക്കണ്ഡേയൻ (ഭാഗം B: യമന്റെ വരവ്)

- **Video file:** `s02ep01-b.mp4` (`SHA-256: 9bda7958ce78291a183b953c1edeb8d5a8f00db24e897b5125ea7a8539e85b45`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `3498` frames, `145.75 s` (true narration `144.08 s`), `94.04 MiB` (`98,610,921` B / `95M`), AAC stereo `48 kHz` (`199 kbps`), `-16.1 LUFS` integrated, `LRA 3.6 LU`, `-3.6 dBFS` true peak (mono-fold identical, calibration `+6.4 dB`), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep01-b-cover.jpg` — `1080×1920`, `546K` (`558,125` B), `SHA-256: f8c3a1e8cfff392976aa5909eae722de1bb461c36f0fa434b62cac829804482b`
- **Source export:** `seasons/season-02/episodes/episode-01/ep1-build/part-b/exports/S02E01-B-captioned.mp4` *(cover: `S02E01-B-cover.jpg`; untouched pre-hook v0.2 AI Studio 24 kHz mono WAV preserved at `ep1-build/part-b/audio/recordings/S02E01-B-narration-original.wav`, SHA-256 `73044d0e…a2a1ebf7`, losslessly upsampled to 48 kHz for mixing without modifying the header)*
- **Branding & effects:** Signature Ep 3/4/5 `കഥാനേരം` header/footer (`S02 / E01B`, `യമന്റെ വരവ്`), localized `cv2.remap` animation across `B-SH01`–`B-SH04`, 10 transitions (`exhale_dissolve`, `soft_dissolve`, `shadow_dip`, `light_dissolve`, `mist_dissolve`, `sharp_cut` doorway reveal for Yama, `wind_sweep`), verified lamp-flame glows + subtle tear highlights + cool twilight mist bands, progressive 6-LUT arc (`fading_evening`, `solemn_confession`, `longing_shadow`, `devotion_amber`, `yama_slate`, `tense_threshold`), original forest-ashram ambience bed hushing before Yama's arrival, 15 CC0 1.0 SFX cues (14 unique files; see `ep1-build/part-b/review/CREDITS-sfx.txt`), animated Malayalam captions verified verbatim vs `AUDIO_TAGGED_RECORDED_V02.txt` (`39` cues, max `824.9 px` / `840 px`, max `3` lines, min `38 px`, `17` step-down cues, `0` overflow).
- **Audio version note:** Built on the supplied **pre-hook v0.2** recording.
- **Title:** മാർക്കണ്ഡേയൻ — ഭാഗം B: സത്യം അറിഞ്ഞ ബാലനും യമന്റെ വരവും
- **Base series title:** മാർക്കണ്ഡേയനെ തേടി യമൻ വന്നപ്പോൾ
- **Cover headline:** യമൻ വന്നപ്പോൾ — സത്യം അറിഞ്ഞ ബാലന്റെ അചഞ്ചലമായ ഭക്തി (`ഭാഗം B / S02E01-B`)
- **Description:**

```text
മാർക്കണ്ഡേയനെ തേടി യമൻ വന്നപ്പോൾ (ഭാഗം B/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

പതിനാറാം വയസ്സിന്റെ സായാഹ്നം അടുത്തതോടെ ആശ്രമത്തിലെ പ്രസന്നത മെല്ലെ മങ്ങി. പൂജയ്ക്കായി പൂക്കൾ കൊണ്ടുവന്ന മാർക്കണ്ഡേയൻ മൺവിളക്കിനരികിൽ അമ്മയുടെ കണ്ണുനീരും അച്ഛന്റെ തളർച്ചയും കണ്ട് കാര്യം ചോദിച്ചു. മൃകണ്ഡു വർഷങ്ങൾക്കു മുമ്പ് ചോദിച്ചുവാങ്ങിയ വരത്തെയും ആയുസ്സിന്റെ പതിനാറാം അതിരിനെയും കുറിച്ച് മകനോട് തുറന്നുപറഞ്ഞു. എന്നാൽ തളരാതെ അമ്മയെ ആശ്വസിപ്പിച്ച് മാർക്കണ്ഡേയൻ കാട്ടിലെ ചെറിയ ശിവലിംഗത്തിനരികിൽ അചഞ്ചലമായ ഭക്തിയിൽ മുഴുകി.

വിധിക്കപ്പെട്ട ആ ദിവസം ഉച്ചയോടെ കിളികൾ നിശ്ശബ്ദരായി; തണുത്ത കാറ്റിൽ വിളക്കിന്റെ നാളം ചാഞ്ഞു. പ്രപഞ്ചധർമത്തിന്റെ ഗൗരവമേറിയ കാവൽക്കാരനായി യമൻ വാതിൽക്കൽ പ്രത്യക്ഷപ്പെട്ടു. ആയുസ്സിന്റെ നിയമം അദ്ദേഹം ഓർമിപ്പിച്ചപ്പോൾ, ഭയം നുരയുമ്പോഴും കൈവിടാത്ത വിശ്വാസത്തോടെ മാർക്കണ്ഡേയൻ ശിവലിംഗത്തെ മുറുകെ ചേർത്തുപിടിച്ചു — യമന്റെ പ്രതീകാത്മകമായ പാശം ഇരുട്ടിലൂടെ ഭക്തനും ആരാധനാമൂർത്തിക്കും നേരെ നീങ്ങി.

ഈ ഭാഗം റെക്കോർഡ് ചെയ്ത v0.2 (പ്രീ-ഹുക്ക്) ശബ്ദരേഖ അടിസ്ഥാനമാക്കിയാണ് തയ്യാറാക്കിയത്.

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #മാർക്കണ്ഡേയൻ`
- **Pinned comment:** മാർക്കണ്ഡേയൻ എന്ന കഥയിലെ ഏത് ഉപകഥയോ കഥാപാത്രത്തിന്റെ തീരുമാനമോ ആണ് നിങ്ങൾ ആദ്യമായി ശ്രദ്ധിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s02ep01-c` — മാർക്കണ്ഡേയൻ (ഭാഗം C: കാലാന്തകന്റെ സംരക്ഷണം)

- **Video file:** `s02ep01-c.mp4` (`SHA-256: 198fb82669c9d3e9dd2b3171b31746d9e2e6526dd19814eef9f0d81ce243d550`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `3576` frames, `149.00 s` (true narration `146.84 s`), `105.21 MiB` (`110,319,807` B / `106M`), AAC stereo `48 kHz` (`199 kbps`), `-16.1 LUFS` integrated, `LRA 3.8 LU`, `-3.1 dBFS` true peak (mono-fold identical, calibration `+6.3 dB`), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep01-c-cover.jpg` — `1080×1920`, `665K` (`680,091` B), `SHA-256: 07dac25cbb32a38ee1db16d9ff4f63ffe9e10eec7cece1d186a093477322fdf6`
- **Source export:** `seasons/season-02/episodes/episode-01/ep1-build/part-c/exports/S02E01-C-captioned.mp4` *(cover: `S02E01-C-cover.jpg`; untouched pre-hook v0.2 AI Studio 24 kHz mono WAV preserved at `ep1-build/part-c/audio/recordings/S02E01-C-narration-original.wav`, SHA-256 `ffb070a8…ec7c5923`, losslessly upsampled to 48 kHz for mixing without modifying the header)*
- **Branding & effects:** Signature Ep 3/4/5 `കഥാനേരം` header/footer (`S02 / E01C`, `കാലാന്തകന്റെ സംരക്ഷണം`), localized `cv2.remap` animation across `B-SH04` and `C-SH01`–`C-SH04`, 9 transitions (`mist_dissolve`, `divine_flash`, `light_dissolve`, `exhale_dissolve`, `soft_dissolve`, `fade_through_black`), cosmic time-freeze motes + stone floor tremor (`C01`), golden lamp flare (`C02`), radiant Kalantaka halo/god-rays (`C03`–`C05`), verified doorway shrine lamps (`C08`), dark amber embers for the Vrikasura epilogue teaser (`C10`), progressive 6-LUT arc (`tense_threshold`, `divine_gold`, `still_majesty`, `sacred_compassion`, `morning_reunion`, `epilogue_vrikasura`), original forest-ashram ambience bed dropping near silence during cosmic halt, 14 CC0 1.0 SFX cues (12 unique files incl. `kit/riser.ogg` by BeaconStudio; see `ep1-build/part-c/review/CREDITS-sfx.txt`), animated Malayalam captions verified verbatim vs `AUDIO_TAGGED_RECORDED_V02.txt` (`35` cues, max `839.6 px` / `840 px`, max `4` lines, min `36 px`, `15` step-down cues, `0` overflow).
- **Audio version note:** Built on the supplied **pre-hook v0.2** recording.
- **Title:** മാർക്കണ്ഡേയൻ — ഭാഗം C: കാലാന്തകന്റെ സംരക്ഷണവും നിലയ്ക്കാത്ത വിളക്കും
- **Base series title:** മാർക്കണ്ഡേയനെ തേടി യമൻ വന്നപ്പോൾ
- **Cover headline:** കാലാന്തകൻ — മരണത്തിന്റെ നിയമം ഭക്തിക്കു മുന്നിൽ വണങ്ങിയ നിമിഷം (`ഭാഗം C / S02E01-C`)
- **Description:**

```text
മാർക്കണ്ഡേയനെ തേടി യമൻ വന്നപ്പോൾ (ഭാഗം C/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

യമന്റെ പാശം ശിവലിംഗത്തിന്റെ പരിസരത്തെ തൊട്ട നിമിഷം കാറ്റും കാലത്തിന്റെ ഒഴുക്കും നിശ്ചലമായി; ആശ്രമത്തിന്റെ കൽത്തറ ചെറുതായി വിറച്ചു. ഇരുട്ടിനെ കീറിമുറിച്ച് പ്രഭാവലയം പരന്നു, മൺവിളക്കിന്റെ നാളം സ്വർണവർണത്തിൽ ആളിക്കത്തി — ഭക്തനെ ചേർത്തുപിടിച്ച ശിലാലിംഗത്തിനരികിൽ ശിവൻ പ്രൗഢവും പ്രശാന്തവുമായ കാലാന്തകനായി പ്രത്യക്ഷപ്പെട്ടു. അചഞ്ചലമായ മരണനിയമവും അതിരറ്റ ഭക്തസംരക്ഷണവും നേർക്കുനേർ നിന്ന ആ നിമിഷം, മുന്നിൽ നിൽക്കുന്നത് സമയത്തിനും മരണത്തിനും അപ്പുറമുള്ള ശിവശക്തിയാണെന്ന് തിരിച്ചറിഞ്ഞ യമൻ പാശം ആദരവോടെ താഴ്ത്തി തലകുനിച്ചു.

ഭഗവാൻ മാർക്കണ്ഡേയന്റെ തോളിൽ കൈവച്ച് അവന് ദീർഘായുസ്സും അനശ്വരമായ അനുഗ്രഹവും നൽകി. പിറ്റേന്ന് പ്രഭാതത്തിൽ ഓടിയെത്തിയ മൃകണ്ഡുവും മരുദ്വതിയും തെളിഞ്ഞുകത്തുന്ന മൺവിളക്കിനരികിൽ പുഞ്ചിരിച്ചുകൊണ്ട് നിൽക്കുന്ന സ്വന്തം മകനെ ആശ്ലേഷിച്ചു. വിവിധ പുരാണങ്ങളിൽ അനേകം യുഗങ്ങൾ കണ്ട ജ്ഞാനിയായ മഹർഷിയായി മാർക്കണ്ഡേയൻ വീണ്ടും കടന്നുവരുന്നു. മരണത്തിന്റെ വാതിൽപ്പടിയിലും വിശ്വാസം കൈവിടാത്ത ആ ബാലന്റെ കഥ പൂർത്തിയാകുമ്പോൾ, അടുത്തതായി കാത്തിരിക്കുന്നത് വൃകാസുരന്റെ വിചിത്രകഥയാണ്.

ഈ ഭാഗം റെക്കോർഡ് ചെയ്ത v0.2 (പ്രീ-ഹുക്ക്) ശബ്ദരേഖ അടിസ്ഥാനമാക്കിയാണ് തയ്യാറാക്കിയത്.

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #മാർക്കണ്ഡേയൻ`
- **Pinned comment:** മാർക്കണ്ഡേയൻ എന്ന കഥയിലെ ഏത് ഉപകഥയോ കഥാപാത്രത്തിന്റെ തീരുമാനമോ ആണ് നിങ്ങൾ ആദ്യമായി ശ്രദ്ധിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s02ep02-a` — വൃകാസുരൻ (ഭാഗം A: കേദാരത്തിലെ തപസ്സ്)

- **Video file:** `s02ep02-a.mp4` (`SHA-256: 5e19e97d003748a273f7f0d8c0e924418bafe3b7492d8fedc01b9d29e1bbac2c`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `4020` frames, `167.50 s` (true narration `165.71 s`), `112.56 MiB` (`118,026,332` B), AAC stereo `48 kHz` (`202 kbps`), `-16.1 LUFS` integrated, `LRA 4.3 LU`, `-3.5 dBFS` true peak (mono-fold identical), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep02-a-cover.jpg` — `1080×1920`, `598K` (`611,779` B), `SHA-256: ce7209dea4c7b1bf747ac16bd3b1b27dd5b19fa885f6b4ae111e3d9e3b521197`
- **Source export:** `seasons/season-02/episodes/episode-02/ep2-build/part-a/exports/S02E02-A-captioned.mp4` *(cover: `S02E02-A-cover.jpg`; original AI Studio WAV preserved at `ep2-build/part-a/audio/recordings/S02E02-A-narration-original.wav`, raw PCM 24 kHz mono read bypassing `byterate=96000` header quirk)*
- **Music & SFX (new approved 4-track epic Mixkit standard — zero white noise):** 6 labeled cues from `planning/MUSIC_LIBRARY.md` (`#21` `sacred_flute_opening` → `#21` `indian_flute_sitar_warm` → `#127` `deep_penance_horizon` → `#587` `epic_strings_setup` → `#614` `solemn_piano_dilemma` → `#614` `hushed_piano_epilogue`), `2.2 s` equal-power cosine crossfades, `-35.0 LUFS` pre-duck, EQ pocket (`HPF 60 Hz`, `-3.5 dB @ 2.4 kHz`, `LPF 10.5 kHz`), sidechain `ratio=6`. Anti-white-noise QA: median spectral flatness **`0.000006`**, HF `>4.5 kHz` **`1.21%`**, voice-over-music active-speech separation **`+19.96 dB` pre-duck**. 5 sparse CC0 1.0 one-shot SFX cues inside breath pauses (Mixkit Stock Music Free License verified `2027-01-01`; logged in `ep2-build/part-a/review/CREDITS-sfx.txt`).
- **Branding, animation & captions:** Signature `കഥാനേരം` header/footer (`S02 / E02A` in `DejaVuSans`, `കേദാരത്തിലെ തപസ്സ്`), 11 multi-angle scenes across `A-SH01`–`A-SH04`, grid-verified `cv2.remap` character/cloth/hair/cobra/foliage animation, pinned ritual flames + crescent/trident glint + drifting snow/mist motes, progressive 9-LUT arc, story-motivated transitions (`soft_dissolve`, `mist_dissolve`, `wind_sweep`, `exhale_dissolve`, `sharp_cut`, `divine_flash`, `light_dissolve`, `shadow_dip`). Captions: `42` cues verbatim vs `PART_A_TAGGED.txt`, max `838.8 px` / `840 px`, max `3` lines, min `36 px`, `0` overflow.
- **Title:** വൃകാസുരൻ — ഭാഗം A: നാരദന്റെ വഴികാട്ടലും കേദാരത്തിലെ തപസ്സും
- **Base series title:** വൃകാസുരൻ സ്വന്തം വരത്തിൽ കുടുങ്ങിയപ്പോൾ
- **Cover headline:** വൃകാസുരൻ — ഒരൊറ്റ സ്പർശംകൊണ്ട് ഭസ്മമാക്കുന്ന വരം (`ഭാഗം A / S02E02-A`)
- **Description:**

```text
വൃകാസുരൻ സ്വന്തം വരത്തിൽ കുടുങ്ങിയപ്പോൾ (ഭാഗം A/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

ഒരൊറ്റ സ്പർശംകൊണ്ട് ആരെയും ഭസ്മമാക്കാനുള്ള വരം — വരദാതാവായ ദൈവത്തിന്റെ മുന്നിൽ ഒരാൾ ഇങ്ങനെയൊരു വരം ചോദിച്ചാൽ? ഭാഗവതം പത്താം സ്കന്ധത്തിലെ ഈ വിസ്മയകരമായ കഥയുടെ കേന്ദ്രം വൃകാസുരനാണ്. അവൻ ശകുനിയുടെ മകനായിരുന്നു; എന്നാൽ മഹാഭാരതത്തിലെ ചൂതാട്ടക്കളത്തിലെ കുപ്രസിദ്ധനായ ശകുനിയല്ല, വേറൊരു അസുരപിതാവിന്റെ പുത്രനായിരുന്നു അവൻ.

മഞ്ഞുവീഴുന്ന മലമ്പാതയിൽ നാരദമുനിയെ കണ്ടുമുട്ടിയ വൃകാസുരൻ കേദാരത്തിലെ തണുത്ത പാറക്കൂട്ടങ്ങളിൽ അതികഠിനമായ തപസ്സ് തുടങ്ങി. ഏഴാം ദിവസം അവന്റെ മുന്നിൽ കരുണാർദ്രനായി പ്രത്യക്ഷപ്പെട്ട ശിവൻ നൽകിയ ആ വരം ഒരു വലിയ ദുരന്തത്തിന് തുടക്കമിട്ടു.

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #വൃകാസുരൻ`
- **Pinned comment:** വൃകാസുരൻ എന്ന കഥയിലെ ഏത് ഉപകഥയോ കഥാപാത്രത്തിന്റെ തീരുമാനമോ ആണ് നിങ്ങൾ ആദ്യമായി ശ്രദ്ധിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s02ep02-b` — വൃകാസുരൻ (ഭാഗം B: വരദാതാവിനെ പിന്തുടർന്ന്)

- **Video file:** `s02ep02-b.mp4` (`SHA-256: 9316bddf7e47ee8fc1833d5cd81f1e935b72cd178df2ba4856320bfb8f594b75`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `3797` frames, `158.21 s` (true narration `156.70 s`), `108.58 MiB` (`113,858,768` B), AAC stereo `48 kHz` (`200 kbps`), `-16.0 LUFS` integrated, `LRA 3.9 LU`, `-3.4 dBFS` true peak (mono-fold identical), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep02-b-cover.jpg` — `1080×1920`, `614K` (`628,737` B), `SHA-256: f118c4fb841835b6d5080ac61b97efd060a492ab56a9c7719c12c824a0c3d1ab`
- **Source export:** `seasons/season-02/episodes/episode-02/ep2-build/part-b/exports/S02E02-B-captioned.mp4` *(cover: `S02E02-B-cover.jpg`; original AI Studio WAV preserved at `ep2-build/part-b/audio/recordings/S02E02-B-narration-original.wav`, raw PCM 24 kHz mono read bypassing `byterate=96000` header quirk)*
- **Music & SFX (new approved 4-track epic Mixkit standard — zero white noise):** 6 labeled cues from `planning/MUSIC_LIBRARY.md` (`#614` `solemn_piano_dilemma` → `#614` `emotional_strings_weight` → `#587` `epic_orchestral_climax` → `#127` `mist_sunset_intro` → `#21` `indian_flute_sitar_warm` → `#614` `hushed_piano_epilogue`), `2.2 s` equal-power cosine crossfades, `-35.0 LUFS` pre-duck, EQ pocket (`HPF 60 Hz`, `-3.5 dB @ 2.4 kHz`, `LPF 10.5 kHz`), sidechain `ratio=6`. Anti-white-noise QA: full-band median spectral flatness **`0.000021`** (passband `0.000724`), HF `>4.5 kHz` **`1.31%`**, voice-over-music active-speech separation **`+20.11 dB` pre-duck**. 5 sparse CC0 1.0 one-shot SFX cues inside breath pauses (Mixkit Stock Music Free License verified `2027-01-01`; logged in `ep2-build/part-b/review/CREDITS-sfx.txt`).
- **Branding, animation & captions:** Signature `കഥാനേരം` header/footer (`S02 / E02B` in `DejaVuSans`, `വരദാതാവിനെ പിന്തുടർന്ന്`), 12 multi-angle scenes across `B-SH01`–`B-SH04`, grid-verified `cv2.remap` palm tremor/chase hair & cloth/fleeing birds/bells/banyan canopy animation, pinned shrine lamp flicker, subtle Vishnu pupil catchlight glint, progressive 9-LUT arc, 6 story-motivated transitions. Captions: `45` cues verbatim vs `PART_B_TAGGED.txt`, max `835.0 px` / `840 px`, max `4` lines, min `36 px`, `0` overflow.
- **Title:** വൃകാസുരൻ — ഭാഗം B: വരദാതാവിനെ പിന്തുടർന്ന അസുരനും ബ്രഹ്മചാരിയും
- **Base series title:** വൃകാസുരൻ സ്വന്തം വരത്തിൽ കുടുങ്ങിയപ്പോൾ
- **Cover headline:** വൃകാസുരൻ — വരം നൽകിയ ദൈവത്തിനു നേരെ ഒരു ഭക്തൻ (`ഭാഗം B / S02E02-B`)
- **Description:**

```text
വൃകാസുരൻ സ്വന്തം വരത്തിൽ കുടുങ്ങിയപ്പോൾ (ഭാഗം B/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

തന്നെ കരുണയോടെ അനുഗ്രഹിച്ച ശിവനിൽത്തന്നെ ആ ഭീകരവരം പരീക്ഷിക്കാൻ വൃകാസുരൻ കൈയുയർത്തി. നൽകിയ വാക്കിന്റെ ഭാരം മുന്നിൽ നിന്നപ്പോൾ, ലോകനാഥൻ പിന്നോട്ടുമാറി; പാറക്കെട്ടുകളും താഴ്വരകളും വിറച്ചുകൊണ്ട് ആ വിചിത്രമായ പിന്തുടരൽ തുടങ്ങി.

മലയിറങ്ങി വെയിലേറ്റ കാട്ടുവഴിയിലെ വലിയ ആൽമരത്തണലിൽ വൃകാസുരനെ കാത്തുനിന്നത് ഒരു ശാന്തനായ യുവബ്രഹ്മചാരിയായിരുന്നു — ലോകത്തെ രക്ഷിക്കാൻ വേഷം മാറി എത്തിയ സാക്ഷാൽ വിഷ്ണു.

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #വൃകാസുരൻ`
- **Pinned comment:** വൃകാസുരൻ എന്ന കഥയിലെ ഏത് ഉപകഥയോ കഥാപാത്രത്തിന്റെ തീരുമാനമോ ആണ് നിങ്ങൾ ആദ്യമായി ശ്രദ്ധിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s02ep02-c` — വൃകാസുരൻ (ഭാഗം C: ഒരു സംശയത്തിന്റെ ശക്തി)

- **Video file:** `s02ep02-c.mp4` (`SHA-256: 626cbad66ab304b7cbb60cc39c11f18ec415f94e3a99642f0f152171b452b5fc`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `4100` frames, `170.83 s` (true narration `169.23 s`), `113.80 MiB` (`119,327,896` B), AAC stereo `48 kHz` (`202 kbps`), `-16.1 LUFS` integrated, `LRA 3.7 LU`, `-3.0 dBFS` true peak (mono-fold identical), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep02-c-cover.jpg` — `1080×1920`, `750K` (`767,774` B), `SHA-256: a5d3751ef279094333c5133f42013f70c3993ecc5ca094f4d345696478c7d927`
- **Source export:** `seasons/season-02/episodes/episode-02/ep2-build/part-c/exports/S02E02-C-captioned.mp4` *(cover: `S02E02-C-cover.jpg`; original AI Studio WAV preserved at `ep2-build/part-c/audio/recordings/S02E02-C-narration-original.wav`, raw PCM 24 kHz mono read bypassing `byterate=96000` header quirk)*
- **Music & SFX (new approved 4-track epic Mixkit standard — zero white noise):** 6 labeled cues from `planning/MUSIC_LIBRARY.md` (`#614` `solemn_piano_dilemma` → `#614` `emotional_strings_weight` → `#127` `quiet_aftermath_fade` → `#21` `indian_flute_resolution` → `#127` `deep_penance_horizon` → `#614` `hushed_piano_epilogue`), `2.2 s` equal-power cosine crossfades, `-35.0 LUFS` pre-duck, EQ pocket (`HPF 60 Hz`, `-3.5 dB @ 2.4 kHz`, `LPF 10.5 kHz`), sidechain `ratio=6`. Anti-white-noise QA: median spectral flatness **`0.000042`**, HF `>4.5 kHz` **`0.43%`**, voice-over-music active-speech separation **`+20.1 dB` pre-duck**. 5 sparse CC0 1.0 one-shot SFX cues inside breath pauses (Mixkit Stock Music Free License verified `2027-01-01`; logged in `ep2-build/part-c/review/CREDITS-sfx.txt`).
- **Branding, animation & captions:** Signature `കഥാനേരം` header/footer (`S02 / E02C` in `DejaVuSans`, `ഒരു സംശയത്തിന്റെ ശക്തി`), 13 multi-angle scenes across `C-SH01`–`C-SH04`, grid-verified `cv2.remap` breathing/nod/trembling palm/drifting dry leaves & golden sunbeams/Vishnu silk & chakra glint/Shiva cobra & crescent glint, progressive 13-LUT arc ending in Halahala slate-indigo ash teaser, story-motivated transitions (`soft_dissolve`, `exhale_dissolve`, `sharp_cut`, `mist_dissolve`, `fade_through_black`, `light_dissolve`, `shadow_dip`). Captions: `44` cues verbatim vs `PART_C_TAGGED.txt`, max `835.2 px` / `840 px`, max `3` lines, min `36 px`, `0` overflow.
- **Title:** വൃകാസുരൻ — ഭാഗം C: ഒരു സംശയത്തിന്റെ ശക്തിയും വേറിട്ട വഴിയും
- **Base series title:** വൃകാസുരൻ സ്വന്തം വരത്തിൽ കുടുങ്ങിയപ്പോൾ
- **Cover headline:** വൃകാസുരൻ — ആയുധമില്ലാതെ ഒരു ചോദ്യം ജയിച്ചപ്പോൾ (`ഭാഗം C / S02E02-C`)
- **Description:**

```text
വൃകാസുരൻ സ്വന്തം വരത്തിൽ കുടുങ്ങിയപ്പോൾ (ഭാഗം C/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

ആയുധമില്ലാതെ, പോരാട്ടമില്ലാതെ, മനസ്സിൽ വീഴുന്ന സംശയത്തിന്റെ ഒരൊറ്റ വിത്തുകൊണ്ട് യുവബ്രഹ്മചാരിയായ വിഷ്ണു ശിവനെപ്പോലും കുഴക്കിയ ആ അജയ്യവരം ഉടച്ചു. പലർക്കും ഈ കഥ കേൾക്കുമ്പോൾ ഭസ്മാസുരനും മോഹിനിയുടെ നൃത്തവും ഓർമവരാം; എന്നാൽ അത് വേറെയൊരു കഥാരൂപമാണ് — ഭാഗവതം പത്താം സ്കന്ധത്തിലെ വൃകാസുരകഥയിൽ വിഷ്ണു എത്തുന്നത് ബ്രഹ്മചാരിയുടെ ശാന്തമായ വേഷത്തിലാണ്.

അടുത്ത കഥയിൽ ശിവന്റെ മുന്നിൽ ഉയർന്നത് ഒരൊറ്റ അസുരന്റെ വരമായിരുന്നില്ല — അമൃതം തേടിയ പാലാഴിമഥനത്തിൽനിന്ന് ആദ്യം ഉയർന്നത് ലോകം വിഴുങ്ങുന്ന കറുത്ത ഹാലാഹലപ്പുകയായിരുന്നു!

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #വൃകാസുരൻ`
- **Pinned comment:** വൃകാസുരൻ എന്ന കഥയിലെ ഏത് ഉപകഥയോ കഥാപാത്രത്തിന്റെ തീരുമാനമോ ആണ് നിങ്ങൾ ആദ്യമായി ശ്രദ്ധിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

---

## `s02ep03-a` — നീലകണ്ഠൻ (ഭാഗം A: കടലിലെ ഒരുമ)

- **Video file:** `s02ep03-a.mp4` (`SHA-256: 41856519b7a5ef2cb09efcc8b6037b3e9480aaf45271910ec828f766455a9485`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `4056` frames, `169.00 s` (true narration `167.06 s`), `120.85 MiB` (`126,725,223` B), AAC stereo `48 kHz` (`198 kbps`), `-16.0 LUFS` integrated, `LRA 3.4 LU`, `-3.9 dBFS` true peak (mono-fold identical), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep03-a-cover.jpg` — `1080×1920`, `649K` (`663,812` B), `SHA-256: 01d5396c7eba3cf51999f19aabec300187a6a6aad18b33e277777fcc00ba9314`
- **Source export:** `seasons/season-02/episodes/episode-03/ep3-build/part-a/exports/S02E03-A-captioned.mp4` *(cover: `S02E03-A-cover.jpg`; original AI Studio WAV preserved at `ep3-build/part-a/audio/recordings/S02E03-A-narration-original.wav`, raw PCM 24 kHz mono read bypassing `byterate=96000` header quirk)*
- **Music & SFX (approved 4-track epic Mixkit standard — zero white noise):** 6 labeled cues from `planning/MUSIC_LIBRARY.md` (`#614` `solemn_piano_dilemma` → `#614` `emotional_strings_weight` → `#587` `epic_strings_setup` → `#587` `epic_orchestral_climax` → `#21` `sacred_flute_opening` → `#127` `deep_penance_horizon`), `2.2 s` equal-power cosine crossfades, `-35.0 LUFS` pre-duck, EQ pocket (`HPF 60 Hz`, `-3.5 dB @ 2.4 kHz`, `LPF 10.5 kHz`), sidechain `ratio=6`. Anti-white-noise QA: median spectral flatness **`0.000043`**, HF `>4.5 kHz` **`0.067%`**, voice-over-music active-speech separation **`+20.55 dB` pre-duck**. 5 sparse CC0 1.0 one-shot SFX cues inside breath pauses (Mixkit Stock Music Free License verified `2027-01-01`; logged in `ep3-build/part-a/review/CREDITS-sfx.txt`).
- **Branding, animation & captions:** Signature `കഥാനേരം` header/footer (`S02 / E03A` in `DejaVuSans`, `കടലിലെ ഒരുമ`), 12 multi-angle scenes across `A-SH01`–`A-SH04`, grid-verified `cv2.remap` animation incl. Airavata/Durvasa/Indra, Vishnu chakra glow & oil lamp flicker, churning ocean/Vasuki coils, pinned lightning flash, underwater Kurma caustic god-rays/bubbles, progressive LUT arc (`overcast_gold → abyssal_dark`). Captions: `48` cues verbatim vs `PART_A_TAGGED.txt`, max `839.9 px` / `840 px`, max `3` lines, min `42 px`, `0` overflow.
- **Title:** നീലകണ്ഠൻ — ഭാഗം A: ക്ഷീണിച്ച ദേവലോകവും കടലിലെ ഒരുമയും
- **Base series title:** വിഷത്തിന്റെ ഭാരം ഏറ്റെടുത്ത നീലകണ്ഠൻ
- **Cover headline:** നീലകണ്ഠൻ — അമരത്വത്തിനുവേണ്ടി ശത്രുക്കൾ ഒന്നിച്ച കടൽ (`ഭാഗം A / S02E03-A`)
- **Description:**

```text
നീലകണ്ഠൻ (ഭാഗം A/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

ദുർവാസാമുനിയുടെ ശാപത്തിൽ ശക്തിയും ഐശ്വര്യവും നഷ്ടപ്പെട്ട ദേവലോകം അവസാന അഭയമായി വിഷ്ണുവിന്റെ മുന്നിലെത്തി. ശത്രുക്കളായ അസുരരുമായി താൽക്കാലിക സന്ധിചെയ്ത് മന്ദരപർവതവും വാസുകിയും ഉപയോഗിച്ച് ക്ഷീരസമുദ്രം കടയാനായിരുന്നു അദ്ദേഹത്തിന്റെ നിർദേശം. പർവതം ആഴങ്ങളിലേക്ക് താഴ്ന്നപ്പോൾ വിഷ്ണു കൂർമ്മരൂപത്തിൽ അത് താങ്ങിനിർത്തി — പക്ഷേ അമൃതം തേടിയ ആ കടലിൽനിന്ന് ആദ്യം ഉയർന്നത് മറ്റൊന്നായിരുന്നു!

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #നീലകണ്ഠൻ`
- **Pinned comment:** സമുദ്രമഥനത്തിൽ നിങ്ങളെ ഏറ്റവും ചിന്തിപ്പിച്ചത് ഏത് നിമിഷമാണ് — ദേവ-അസുര സന്ധിയോ, കൂർമ്മരൂപത്തിന്റെ കരുത്തോ?

---

## `s02ep03-b` — നീലകണ്ഠൻ (ഭാഗം B: ഹാലാഹലത്തിന്റെ കാർമേഘം)

- **Video file:** `s02ep03-b.mp4` (`SHA-256: cf247de8d3ad7bc177dc60a5fc938f12ff9af0f8650283d8d8c21a4cdd013a6a`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `3672` frames, `153.00 s` (true narration `151.47 s`), `113.29 MiB` (`118,790,070` B), AAC stereo `48 kHz` (`203 kbps`), `-16.1 LUFS` integrated, `LRA 4.0 LU`, `-3.5 dBFS` true peak (mono-fold identical), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep03-b-cover.jpg` — `1080×1920`, `736K` (`753,234` B), `SHA-256: d1d0863bd5b7f7079eef6b0c352fa674bad821c9ed0e6a8dfaa41974897bcc5a`
- **Source export:** `seasons/season-02/episodes/episode-03/ep3-build/part-b/exports/S02E03-B-captioned.mp4` *(cover: `S02E03-B-cover.jpg`; original AI Studio WAV preserved at `ep3-build/part-b/audio/recordings/S02E03-B-narration-original.wav`, raw PCM 24 kHz mono read bypassing `byterate=96000` header quirk)*
- **Music & SFX (approved 4-track epic Mixkit standard — zero white noise):** 6 labeled cues from `planning/MUSIC_LIBRARY.md` (`#127` `deep_penance_horizon` → `#614` `emotional_strings_weight` → `#614` `solemn_piano_dilemma` → `#21` `sacred_flute_opening` → `#21` `indian_flute_resolution` → `#614` `hushed_piano_epilogue`), `2.2 s` equal-power cosine crossfades, `-35.0 LUFS` pre-duck, EQ pocket (`HPF 60 Hz`, `-3.5 dB @ 2.4 kHz`, `LPF 10.5 kHz`), sidechain `ratio=6`. Anti-white-noise QA: full-band median spectral flatness **`0.000038`** (passband `0.001415`), HF `>4.5 kHz` **`0.265%`**, voice-over-music active-speech separation **`+18.93 dB` pre-duck**. 5 sparse CC0 1.0 one-shot SFX cues inside breath pauses (Mixkit Stock Music Free License verified `2027-01-01`; logged in `ep3-build/part-b/review/CREDITS-sfx.txt`).
- **Branding, animation & captions:** Signature `കഥാനേരം` header/footer (`S02 / E03B` in `DejaVuSans`, `ഹാലാഹലത്തിന്റെ കാർമേഘം`), 13 multi-angle scenes across `B-SH01`–`B-SH04`, pixel-semantic `cv2.remap` Halahala smoke plume & waves, billowing crimson/ochre cloth, hovering glowing violet cloud orb above Shiva's open palm (respecting Bhagavata 8.7 staging), progressive LUT arc (`halahala_storm → storm_amber`). Captions: `44` cues verbatim vs `PART_B_TAGGED.txt`, max `827.1 px` / `840 px`, max `3` lines, min `36 px`, `0` overflow.
- **Title:** നീലകണ്ഠൻ — ഭാഗം B: ഹാലാഹലത്തിന്റെ കാർമേഘവും പാർവതിയുടെ സമ്മതവും
- **Base series title:** വിഷത്തിന്റെ ഭാരം ഏറ്റെടുത്ത നീലകണ്ഠൻ
- **Cover headline:** നീലകണ്ഠൻ — ലോകത്തിന്റെ വേദന സ്വയം ഏറ്റെടുത്ത നിമിഷം (`ഭാഗം B / S02E03-B`)
- **Description:**

```text
നീലകണ്ഠൻ (ഭാഗം B/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

കലങ്ങിയ തിരമാലകളിൽനിന്ന് ആദ്യം ഉയർന്നത് അമൃതമല്ല — പ്രപഞ്ചത്തെത്തന്നെ വിഴുങ്ങുന്ന കറുത്ത ഹാലാഹലവിഷപ്പുകയായിരുന്നു. അഭയം തേടി കൈലാസത്തിലെത്തിയ ദേവന്മാർക്കും അസുരന്മാർക്കും മുന്നിൽ, പാർവതിയുടെ ധീരമായ സമ്മതത്തോടെ ശിവൻ ആ കൊടുംവിഷം കണ്ഠത്തിൽ ഒതുക്കി. അങ്ങനെ കരുണയുടെ നിറമായി അദ്ദേഹം നീലകണ്ഠൻ എന്നറിയപ്പെട്ടു.

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #നീലകണ്ഠൻ`
- **Pinned comment:** മറ്റുള്ളവരുടെ വേദന സ്വയം ഏറ്റെടുത്ത ശിവന്റെയും പാർവതിയുടെയും ഈ തീരുമാനത്തെ നിങ്ങൾ എങ്ങനെയാണ് കാണുന്നത്?

---

## `s02ep03-c` — നീലകണ്ഠൻ (ഭാഗം C: അമൃതത്തിലേക്കുള്ള പാലം)

- **Video file:** `s02ep03-c.mp4` (`SHA-256: f3dff7ad9ce065bf02fca487d3df42933cbbcad728fb1e7abaef833edf2d9ad3`)
- **Video details:** `1080×1920` (9:16), H.264, `24 fps`, `3600` frames, `150.00 s` (true narration `147.93 s`), `125.89 MiB` (`132,003,379` B), AAC stereo `48 kHz` (`205 kbps`), `-16.1 LUFS` integrated, `LRA 3.5 LU`, `-2.9 dBFS` true peak (mono-fold identical), `0` decode errors
- **Thumbnail file(s):**
  - `s02ep03-c-cover.jpg` — `1080×1920`, `832K` (`851,544` B), `SHA-256: e419a8aae2a04ed1d16b4e92c6ab7bbcce28af881d88db04d40b3e7ea91aac67`
- **Source export:** `seasons/season-02/episodes/episode-03/ep3-build/part-c/exports/S02E03-C-captioned.mp4` *(cover: `S02E03-C-cover.jpg`; original AI Studio WAV preserved at `ep3-build/part-c/audio/recordings/S02E03-C-narration-original.wav`, raw PCM 24 kHz mono read bypassing `byterate=96000` header quirk)*
- **Music & SFX (approved 4-track epic Mixkit standard — zero white noise):** 7 labeled cues from `planning/MUSIC_LIBRARY.md` (`#127` `quiet_aftermath_fade` → `#21` `indian_flute_resolution` → `#21` `indian_flute_sitar_warm` → `#587` `epic_orchestral_climax` → `#587` `epic_piano_strings_outro` → `#127` `deep_penance_horizon` → `#614` `hushed_piano_epilogue`), `2.2 s` equal-power cosine crossfades, `-35.0 LUFS` pre-duck, EQ pocket (`HPF 60 Hz`, `-3.5 dB @ 2.4 kHz`, `LPF 10.5 kHz`), sidechain `ratio=6`. Anti-white-noise QA: median spectral flatness **`0.000041`**, HF `>4.5 kHz` **`0.99%`**, voice-over-music active-speech separation **`+20.59 dB` pre-duck**. 5 sparse CC0 1.0 one-shot SFX cues inside breath pauses (Mixkit Stock Music Free License verified `2027-01-01`; logged in `ep3-build/part-c/review/CREDITS-sfx.txt`).
- **Branding, animation & captions:** Signature `കഥാനേരം` header/footer (`S02 / E03C` in `DejaVuSans`, `അമൃതത്തിലേക്കുള്ള പാലം`), 13 multi-angle scenes across `C-SH01`–`C-SH04`, grid-verified `cv2.remap` Neelakantha blue-throat shimmer/twinkling stars/crescent glint, churning ocean/Vasuki sway, celestial treasures & lotus Lakshmi glow, Dhanvantari golden nectar pot radiance & rival-bank tension, 12-LUT arc ending in `ganga_indigo_night` teaser for `S02E04`. Captions: `34` cues verbatim vs `PART_C_TAGGED.txt`, max `838.2 px` / `840 px`, max `4` lines, min `36 px`, `0` overflow.
- **Title:** നീലകണ്ഠൻ — ഭാഗം C: വിഷത്തിൽനിന്ന് അമൃതത്തിലേക്കുള്ള പാലം
- **Base series title:** വിഷത്തിന്റെ ഭാരം ഏറ്റെടുത്ത നീലകണ്ഠൻ
- **Cover headline:** നീലകണ്ഠൻ — വിഷത്തിനു പിന്നാലെ ഉയർന്ന അമൃതവും ആർത്തിയും (`ഭാഗം C / S02E03-C`)
- **Description:**

```text
നീലകണ്ഠൻ (ഭാഗം C/3) — കഥാനേരം (ശിവന്റെ അത്ഭുതകഥകൾ).

കറുത്ത വിഷപ്പുക മാറി നക്ഷത്രങ്ങൾ വീണ്ടും തെളിഞ്ഞപ്പോൾ, നീലനിറം പടർന്ന കണ്ഠവുമായി ശിവൻ ശാന്തമായി നിന്നു. വീണ്ടും തുടങ്ങിയ സമുദ്രമഥനത്തിൽ കാമധേനുവും ഉച്ചൈഃശ്രവസ്സും ഐരാവതവും ലക്ഷ്മീദേവിയും ഒടുവിൽ സുവർണകലശവുമായി ധന്വന്തരിയും ഉയർന്നു — ഒപ്പം ദേവാസുരന്മാരുടെ പഴയ ആർത്തിയും! അടുത്ത കഥയിൽ ആകാശത്തുനിന്ന് ഇറങ്ങിവന്ന ഗംഗാപ്രവാഹത്തെ ശിവൻ എങ്ങനെ തടഞ്ഞുവെന്ന് കാണാം.

വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.
```

- **Hashtags:** `#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #നീലകണ്ഠൻ`
- **Pinned comment:** വിഷത്തെ സ്വന്തം കണ്ഠത്തിൽ ഒതുക്കിയ ശിവൻ അടുത്തതായി ഗംഗാപ്രവാഹത്തെ നേരിടാനാണ് ഒരുങ്ങുന്നത് — നിങ്ങൾ കേട്ട ഗംഗാവതരണകഥയിലെ ഏറ്റവും ഇഷ്ടപ്പെട്ട ഭാഗം ഏതാണ്?
