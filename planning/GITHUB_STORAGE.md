# GitHub Releases Media Storage & Recovery Guide

Updated: `2027-01-02T14:16:12+05:30`  
Repository: `https://github.com/shad-ct/HINDU-MYTHOLOGY`  

Heavy media files (`.mp4`, `.wav`, `.mp3`, `.zip`, `.dat`, episode/demo/trailer images, and `finish/` copies) are **not** stored in Git history (`.git/`). They are stored as **GitHub Release assets** so the repository stays small, pushes never hit GitHub's `100 MiB` per-file Git limit, and deleting older local episode media actually frees disk space.

## What Stays on Disk vs. on GitHub

| Category | Git `main` | GitHub Releases | Local Disk |
| --- | --- | --- | --- |
| Scripts, docs, prompts, manifests, build tools, `.srt`/`.vtt`/`.ass`, `finish/README.md` | Tracked | — | Always kept |
| Character reference PNGs & specs (`characters/`) | Tracked | — | Always kept |
| Latest completed episode + WIP unrecorded episodes | Metadata only | Backed up | Kept until superseded |
| Older completed episodes (MP4, WAV, ZIP, stills, review frames, `finish/` copies) | Ignored | Backed up (SHA-256 verified) | Pruned (restorable anytime) |

## Releases

| Release Tag | Title | Assets | Total Media Size | Source Files | Local Status | Release Link |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `s01-wip-ep06-ep12` | S01E06–E12 WIP Batch Assets Backup | 1 | 247.2 MiB | 94 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01-wip-ep06-ep12) |
| `s01ep01` | S01E01 — ഏകലവ്യൻ | 4 | 255.9 MiB | 44 | Pruned (restorable) | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep01) |
| `s01ep02` | S01E02 — കർണ്ണൻ | 3 | 133.5 MiB | 23 | Pruned (restorable) | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep02) |
| `s01ep03` | S01E03 — അഭിമന്യു | 3 | 255.7 MiB | 42 | Pruned (restorable) | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep03) |
| `s01ep04` | S01E04 — ഘടോൽക്കചൻ | 3 | 577.2 MiB | 61 | Pruned (restorable) | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep04) |
| `s01ep05` | S01E05 — ദ്രോണാചാര്യർ | 3 | 763.2 MiB | 63 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep05) |
| `s02-ep01-03-stills` | S02E01–E03 Production Stills | 1 | 97.1 MiB | 36 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02-ep01-03-stills) |
| `s02ep01-a` | S02E01 Part A — മൃകണ്ഡുവിന്റെ പ്രാർത്ഥന | 3 | 690.8 MiB | 31 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep01-a) |
| `s02ep01-b` | S02E01 Part B — യമന്റെ വരവ് | 3 | 587.3 MiB | 31 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep01-b) |
| `s02ep01-c` | S02E01 Part C — കാലാന്തകന്റെ സംരക്ഷണം | 3 | 635.8 MiB | 30 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep01-c) |
| `s02ep02-a` | S02E02 Part A — കേദാരത്തിലെ തപസ്സ് | 3 | 670.3 MiB | 35 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep02-a) |
| `s02ep02-b` | S02E02 Part B — വരദാതാവിനെ പിന്തുടർന്ന് | 3 | 649.8 MiB | 33 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep02-b) |
| `s02ep02-c` | S02E02 Part C — ഒരു സംശയത്തിന്റെ ശക്തി | 3 | 674.3 MiB | 37 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep02-c) |
| `s02ep03-a` | S02E03 Part A — കടലിലെ ഒരുമ | 3 | 711.7 MiB | 36 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep03-a) |
| `s02ep03-b` | S02E03 Part B — ഹാലാഹലത്തിന്റെ കാർമേഘം | 3 | 662.4 MiB | 34 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep03-b) |
| `s02ep03-c` | S02E03 Part C — അമൃതത്തിലേക്കുള്ള പാലം | 3 | 713.1 MiB | 34 | Kept locally | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep03-c) |
| `trailer-series-launch` | Series Launch Trailer — കഥാനേരം | 4 | 208.3 MiB | 89 | Pruned (restorable) | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/trailer-series-launch) |

**Total archived on GitHub Releases:** 17 releases, 49 assets, 8.3 GiB (exact byte sizes + SHA-256 digests in [`GITHUB_STORAGE_MANIFEST.json`](GITHUB_STORAGE_MANIFEST.json)).

## How to Recover Archived Media

All commands assume you are inside the repo root and signed in to GitHub CLI (`gh auth status`).

### 1. Restore a full episode back to its original folders (recommended)

```bash
# Preview what will be downloaded without changing any files
python3 tools/archive_to_github.py restore --tag s01ep03 --dry-run

# Download, verify SHA-256 checksums, and extract all episode media + finish/ copies
python3 tools/archive_to_github.py restore --tag s01ep03
```

### 2. Grab only the final video or cover thumbnail (no `.tar` extraction)

- **Browser:** Open the release link in the table above and click `<tag>.mp4` or `<tag>-cover.jpg`.
- **CLI (`gh`):**
  ```bash
  gh release download s01ep03 -p 's01ep03.mp4' -p 's01ep03-cover.jpg' -D finish/
  ```

### 3. Recover without Python (manual `gh` + `tar`)

```bash
gh release download s01ep03 -p 's01ep03-media.tar' -D /tmp/
sha256sum /tmp/s01ep03-media.tar   # Compare against the digest listed below
tar -xf /tmp/s01ep03-media.tar -C .
rm /tmp/s01ep03-media.tar
```

### 4. Extract a single file from an episode archive

```bash
gh release download s01ep04 -p 's01ep04-media.tar' -D /tmp/
tar -tf /tmp/s01ep04-media.tar | grep -i 'wav'   # Find exact path inside the archive
tar -xf /tmp/s01ep04-media.tar -C . 'seasons/season-01/episodes/episode-04/Generated Audio December 31, 2026 - 11_20AM.wav'
rm /tmp/s01ep04-media.tar
```

### 5. Set up on a new computer

```bash
git clone https://github.com/shad-ct/HINDU-MYTHOLOGY.git
cd HINDU-MYTHOLOGY
# Scripts, docs, captions, and all 155 character reference PNGs are already present.
# Restore only the specific episode media you need:
python3 tools/archive_to_github.py restore --tag s01ep05
```

### 6. Re-free space after you finish using a restored episode

```bash
# Always preview first (dry-run by default)
python3 tools/archive_to_github.py prune --tag s01ep03 --mode all-media

# Re-verifies remote Release size & SHA-256 before deleting local copies
python3 tools/archive_to_github.py prune --tag s01ep03 --mode all-media --confirm-delete
```

Available `--mode` options: `final-only` (only exported + `finish/` MP4s), `exports-only` (exports + `finish/`), or `all-media` (all MP4/WAV/ZIP/stills/review frames/`finish/` copies). `prune` never touches `characters/`, scripts, docs, captions, or Git-tracked files.

## After Finishing Every New Episode

```bash
# 1. Stage final MP4 + cover in finish/ and update finish/README.md
# 2. Upload & SHA-256 verify the full episode media + finish/ copies
python3 tools/archive_to_github.py upload --tag s01ep06 --title "S01E06 — അശ്വത്ഥാമാവ്"

# 3. Verify 0 unprotected files across the workspace
python3 tools/archive_to_github.py audit

# 4. Commit and push updated docs, captions, finish/README.md, and GITHUB_STORAGE*
git add -A && git commit -m "Archive S01E06" && git push origin main

# 5. Prune the superseded older completed episode locally (keep latest + WIP + characters/)
python3 tools/archive_to_github.py prune --tag s01ep05 --mode all-media
python3 tools/archive_to_github.py prune --tag s01ep05 --mode all-media --confirm-delete
```

## Storage & Privacy Notes

- **Repo visibility:** Check `gh repo view --json isPrivate` — while the repository is **public**, commits and Release assets are publicly downloadable. If you switch the repo to **Private** in GitHub Settings, downloads require `gh auth login` (or a signed-in browser session).
- **Limits & scaling:** GitHub Releases allows up to `2 GiB` per individual asset (`1,000` assets per release) with no hard total release quota, so current usage is well within limits. Because the full planned series spans 80 episodes / 236 parts, avoid archiving redundant multi-hundred-MB uncompressed `picture-master.mp4` files unnecessarily, or consider external object storage (e.g., Cloudflare R2 or Backblaze B2) if the total archive grows into tens of GB.
- **Safety guarantee:** `upload` never deletes local files. `prune` is dry-run by default, refuses to delete anything not present and SHA-256 matched on GitHub Releases, and skips any local file that changed after archiving (`[SKIP-CHANGED]`).
- **Special filenames:** Python `tarfile` preserves Malayalam Unicode filenames and unusual characters (such as newlines in raw WAV downloads) accurately; always extract with `restore` or `tar -xf` rather than shell word-splitting loops.

## Per-Release Asset Summary

### `s01-wip-ep06-ep12` — S01E06–E12 WIP Batch Assets Backup

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01-wip-ep06-ep12
- **Verified at:** `2026-12-31T20:05:47+05:30`
- **Git commit:** `7252d1265902`
- **Assets:**
  - `s01-wip-ep06-ep12-media.tar` — 247.2 MiB (`sha256:2ac0c052ac2ef3ec7ce1e7b712d3b1efec1a626d1a360085a38b490f5a76a5db`)

### `s01ep01` — S01E01 — ഏകലവ്യൻ

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep01
- **Verified at:** `2026-12-31T19:48:44+05:30`
- **Git commit:** `7252d1265902`
- **Assets:**
  - `s01ep01-cover.jpg` — 547.7 KiB (`sha256:7f7ca7244d428f4cdb9cf1aaf8f06e51af73308bbd62a380a946977436283704`)
  - `s01ep01-media.tar` — 227.9 MiB (`sha256:805f55631a3043120e1b17090cc9e6d1cbe4a8f74d6dc570f9eefa6f67c2c3dc`)
  - `s01ep01-thumbnail-landscape.jpg` — 400.0 KiB (`sha256:0f299bcb37dbb9028368564b13316e909fc6c3be9fb229cad94dae5f74b292ac`)
  - `s01ep01.mp4` — 27.1 MiB (`sha256:6b5e5e0990b52fc83e417506b8934a30e4cde4cc83be029d998f0e5f86b3b81f`)

### `s01ep02` — S01E02 — കർണ്ണൻ

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep02
- **Verified at:** `2026-12-31T19:50:10+05:30`
- **Git commit:** `7252d1265902`
- **Assets:**
  - `s01ep02-cover.jpg` — 567.1 KiB (`sha256:d645e0b0fde7ea0ac3cc81bf6deaf8b87f633690388f605606f725b666a14546`)
  - `s01ep02-media.tar` — 112.9 MiB (`sha256:24e3b9762e1fddd8d70c5e3596b96eba93cd5e49434b44483a9d184650abcab6`)
  - `s01ep02.mp4` — 20.0 MiB (`sha256:c34ced6b4e60532b8eabd9af2257d7857cb4d68e5eade1cd8c428e5c73b56b25`)

### `s01ep03` — S01E03 — അഭിമന്യു

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep03
- **Verified at:** `2026-12-31T19:52:35+05:30`
- **Git commit:** `7252d1265902`
- **Assets:**
  - `s01ep03-cover.jpg` — 560.4 KiB (`sha256:35a04e095eaec81082376860a78546522f5e7c4596c7440556217bb5354b742a`)
  - `s01ep03-media.tar` — 234.5 MiB (`sha256:a51b665ac93374e13401d2be2c132c01a90d5af28cfaa7deb1a91e48f6867a32`)
  - `s01ep03.mp4` — 20.6 MiB (`sha256:30d7c0b4e1a917a0c6f21f399426e29d4676947b7eb12adab1ed3a734d53ff9f`)

### `s01ep04` — S01E04 — ഘടോൽക്കചൻ

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep04
- **Verified at:** `2026-12-31T19:58:42+05:30`
- **Git commit:** `7252d1265902`
- **Assets:**
  - `s01ep04-cover.jpg` — 510.0 KiB (`sha256:5b6b9cbf9d8070734131cd57c8aced6c3dc663a8c1044e22b4e42bbc1de353a6`)
  - `s01ep04-media.tar` — 538.2 MiB (`sha256:5cf09cd0e78b3895fc2beb6bf65777da3da5ceac9541f2af3af11d63f0121200`)
  - `s01ep04.mp4` — 38.5 MiB (`sha256:e8f81ae040731a802c87e7e561edbb06c77b28ffc47432d278ed536591ab9369`)

### `s01ep05` — S01E05 — ദ്രോണാചാര്യർ

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep05
- **Verified at:** `2026-12-31T20:03:57+05:30`
- **Git commit:** `7252d1265902`
- **Assets:**
  - `s01ep05-cover.jpg` — 561.6 KiB (`sha256:80b21f21f3179e9ab5077d075a10c4012e4fd2fe0a9804898d8439909f726d7a`)
  - `s01ep05-media.tar` — 643.8 MiB (`sha256:d69e541f6073ea250ff1295327b90699208d8ea62b7b0f55ccdb8a549fb175fd`)
  - `s01ep05.mp4` — 118.8 MiB (`sha256:27f642a6b1b128fe82bd508a25ff4d12085b3f0fac0b822cf117059e00ef4408`)

### `s02-ep01-03-stills` — S02E01–E03 Production Stills

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02-ep01-03-stills
- **Verified at:** `2027-01-02T14:16:12+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02-ep01-03-stills-media.tar` — 97.1 MiB (`sha256:46259ac65bd91191a3539edaea0b8133d8fed91916b0070a3111e22cc5ff3f55`)

### `s02ep01-a` — S02E01 Part A — മൃകണ്ഡുവിന്റെ പ്രാർത്ഥന

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep01-a
- **Verified at:** `2027-01-02T13:31:17+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep01-a-cover.jpg` — 651.9 KiB (`sha256:c2f1d836126b803026c741a56b4ea59c9b4c2bde6369e6e83935ef4967e0f5e5`)
  - `s02ep01-a-media.tar` — 577.9 MiB (`sha256:9bcf2c2f9e83be3e6926f27c44361b3d4bd9965dde063b81e84146097ef6bf2c`)
  - `s02ep01-a.mp4` — 112.2 MiB (`sha256:440bb3f6b68a0072071c7452d16de2ba7ea374a8b3fadc03299b17a53125e65a`)

### `s02ep01-b` — S02E01 Part B — യമന്റെ വരവ്

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep01-b
- **Verified at:** `2027-01-02T13:36:20+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep01-b-cover.jpg` — 545.0 KiB (`sha256:f8c3a1e8cfff392976aa5909eae722de1bb461c36f0fa434b62cac829804482b`)
  - `s02ep01-b-media.tar` — 492.7 MiB (`sha256:a9e92c0cb9710bbc08bb842bb68205d672389d01abb4aa4f2809ea940b8a80d8`)
  - `s02ep01-b.mp4` — 94.0 MiB (`sha256:9bda7958ce78291a183b953c1edeb8d5a8f00db24e897b5125ea7a8539e85b45`)

### `s02ep01-c` — S02E01 Part C — കാലാന്തകന്റെ സംരക്ഷണം

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep01-c
- **Verified at:** `2027-01-02T13:43:10+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep01-c-cover.jpg` — 664.2 KiB (`sha256:07dac25cbb32a38ee1db16d9ff4f63ffe9e10eec7cece1d186a093477322fdf6`)
  - `s02ep01-c-media.tar` — 530.0 MiB (`sha256:45d8d7cf8973278cb718334e39815770d44ebf153729f080b7e764f8c4c7a139`)
  - `s02ep01-c.mp4` — 105.2 MiB (`sha256:198fb82669c9d3e9dd2b3171b31746d9e2e6526dd19814eef9f0d81ce243d550`)

### `s02ep02-a` — S02E02 Part A — കേദാരത്തിലെ തപസ്സ്

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep02-a
- **Verified at:** `2027-01-02T13:49:42+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep02-a-cover.jpg` — 597.4 KiB (`sha256:ce7209dea4c7b1bf747ac16bd3b1b27dd5b19fa885f6b4ae111e3d9e3b521197`)
  - `s02ep02-a-media.tar` — 557.2 MiB (`sha256:ffa1711fca20774d6b01800846625119700f1a5d07337d77bd6b1c8e700eea54`)
  - `s02ep02-a.mp4` — 112.6 MiB (`sha256:5e19e97d003748a273f7f0d8c0e924418bafe3b7492d8fedc01b9d29e1bbac2c`)

### `s02ep02-b` — S02E02 Part B — വരദാതാവിനെ പിന്തുടർന്ന്

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep02-b
- **Verified at:** `2027-01-02T13:57:03+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep02-b-cover.jpg` — 614.0 KiB (`sha256:f118c4fb841835b6d5080ac61b97efd060a492ab56a9c7719c12c824a0c3d1ab`)
  - `s02ep02-b-media.tar` — 540.6 MiB (`sha256:bb2bf9cbffc183944681043561eee1cc84fdfbc0187f5050a9458932a7d02cdc`)
  - `s02ep02-b.mp4` — 108.6 MiB (`sha256:9316bddf7e47ee8fc1833d5cd81f1e935b72cd178df2ba4856320bfb8f594b75`)

### `s02ep02-c` — S02E02 Part C — ഒരു സംശയത്തിന്റെ ശക്തി

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep02-c
- **Verified at:** `2027-01-02T14:01:40+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep02-c-cover.jpg` — 749.8 KiB (`sha256:a5d3751ef279094333c5133f42013f70c3993ecc5ca094f4d345696478c7d927`)
  - `s02ep02-c-media.tar` — 559.8 MiB (`sha256:0cc49c21b2e2494d02ccd87a0c0aae22dec770012147d3b45034a273ae69182d`)
  - `s02ep02-c.mp4` — 113.8 MiB (`sha256:626cbad66ab304b7cbb60cc39c11f18ec415f94e3a99642f0f152171b452b5fc`)

### `s02ep03-a` — S02E03 Part A — കടലിലെ ഒരുമ

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep03-a
- **Verified at:** `2027-01-02T14:06:42+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep03-a-cover.jpg` — 648.3 KiB (`sha256:01d5396c7eba3cf51999f19aabec300187a6a6aad18b33e277777fcc00ba9314`)
  - `s02ep03-a-media.tar` — 590.2 MiB (`sha256:e9a12948822dab83d7566c6517de2f1f3ca8eca1fd24028e4e2a55697e287a21`)
  - `s02ep03-a.mp4` — 120.9 MiB (`sha256:41856519b7a5ef2cb09efcc8b6037b3e9480aaf45271910ec828f766455a9485`)

### `s02ep03-b` — S02E03 Part B — ഹാലാഹലത്തിന്റെ കാർമേഘം

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep03-b
- **Verified at:** `2027-01-02T14:10:25+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep03-b-cover.jpg` — 735.6 KiB (`sha256:d1d0863bd5b7f7079eef6b0c352fa674bad821c9ed0e6a8dfaa41974897bcc5a`)
  - `s02ep03-b-media.tar` — 548.4 MiB (`sha256:257a2b6a0faa6ddcabd6ae7772cde81501fc30cbca3fe8b744a7530b73e8df1c`)
  - `s02ep03-b.mp4` — 113.3 MiB (`sha256:cf247de8d3ad7bc177dc60a5fc938f12ff9af0f8650283d8d8c21a4cdd013a6a`)

### `s02ep03-c` — S02E03 Part C — അമൃതത്തിലേക്കുള്ള പാലം

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s02ep03-c
- **Verified at:** `2027-01-02T14:14:22+05:30`
- **Git commit:** `192db8b2b49f`
- **Assets:**
  - `s02ep03-c-cover.jpg` — 831.6 KiB (`sha256:e419a8aae2a04ed1d16b4e92c6ab7bbcce28af881d88db04d40b3e7ea91aac67`)
  - `s02ep03-c-media.tar` — 586.4 MiB (`sha256:35f831157867f73c7fffba4dd220fb88b1cf073d8ec51e24b4d9ca07260ad3b1`)
  - `s02ep03-c.mp4` — 125.9 MiB (`sha256:f3dff7ad9ce065bf02fca487d3df42933cbbcad728fb1e7abaef833edf2d9ad3`)

### `trailer-series-launch` — Series Launch Trailer — കഥാനേരം

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/trailer-series-launch
- **Verified at:** `2026-12-31T19:46:39+05:30`
- **Git commit:** `7252d1265902`
- **Assets:**
  - `trailer-series-launch-cover.jpg` — 536.4 KiB (`sha256:e41f8406ca86d8c85141730a881d3563b3917ba4fb51964569f18389e6774ba5`)
  - `trailer-series-launch-media.tar` — 191.8 MiB (`sha256:3c3072ed455abf79051d22baea83aee878f6741357f58076b968596a948bf6f2`)
  - `trailer-series-launch-thumbnail-landscape.jpg` — 504.3 KiB (`sha256:513dd7504a2b4214bc2491275c32354bd31ff2a1142231a4fdcba17a0f688155`)
  - `trailer-series-launch.mp4` — 15.5 MiB (`sha256:fc15e608123563824d1c030152580c9f8152c21375cee0948b8d83a0dc61966a`)
