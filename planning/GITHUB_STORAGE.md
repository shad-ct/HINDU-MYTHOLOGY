# GitHub Releases Media Storage Manifest

Updated: `2026-12-31T20:05:47+05:30`  
Repository: `https://github.com/shad-ct/HINDU-MYTHOLOGY`  

Heavy media files (`.mp4`, `.wav`, `.mp3`, `.zip`, `.dat`, episode/demo/trailer images, and `finish/` copies) are **not** stored in Git history (`.git/`). They are stored as **GitHub Release assets** so the repository stays small, pushes never hit the 100 MiB Git file limit, and local episode media can be safely pruned after verification.

Character reference PNGs (`characters/`), scripts, docs, captions (`.srt`/`.vtt`/`.ass`), manifests, build scripts, and `finish/README.md` remain tracked directly in Git `main`.

## Releases

| Release Tag | Title | Assets | Total Media Size | Source Files Backed Up | Release Link |
| --- | --- | ---: | ---: | ---: | --- |
| `s01-wip-ep06-ep12` | S01E06–E12 WIP Batch Assets Backup | 1 | 247.2 MiB | 94 | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01-wip-ep06-ep12) |
| `s01ep01` | S01E01 — ഏകലവ്യൻ | 4 | 255.9 MiB | 44 | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep01) |
| `s01ep02` | S01E02 — കർണ്ണൻ | 3 | 133.5 MiB | 23 | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep02) |
| `s01ep03` | S01E03 — അഭിമന്യു | 3 | 255.7 MiB | 42 | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep03) |
| `s01ep04` | S01E04 — ഘടോൽക്കചൻ | 3 | 577.2 MiB | 61 | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep04) |
| `s01ep05` | S01E05 — ദ്രോണാചാര്യർ | 3 | 763.2 MiB | 63 | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/s01ep05) |
| `trailer-series-launch` | Series Launch Trailer — കഥാനേരം | 4 | 208.3 MiB | 89 | [Open release](https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/trailer-series-launch) |

**Total archived on GitHub Releases:** 7 releases, 21 assets, 2.4 GiB (exact byte sizes + SHA-256 digests in [`GITHUB_STORAGE_MANIFEST.json`](GITHUB_STORAGE_MANIFEST.json)).

## Restore & Prune Commands

```bash
# Check every file on disk is either tracked in Git or verified in a Release
python3 tools/archive_to_github.py audit

# Restore an archived episode's full media back into its original paths
python3 tools/archive_to_github.py restore --tag s01ep03

# Preview what deleting an episode's local media would free (dry-run by default)
python3 tools/archive_to_github.py prune --tag s01ep01 --mode all-media

# Actually delete after verifying remote checksums
python3 tools/archive_to_github.py prune --tag s01ep01 --mode all-media --confirm-delete
```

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

### `trailer-series-launch` — Series Launch Trailer — കഥാനേരം

- **URL:** https://github.com/shad-ct/HINDU-MYTHOLOGY/releases/tag/trailer-series-launch
- **Verified at:** `2026-12-31T19:46:39+05:30`
- **Git commit:** `7252d1265902`
- **Assets:**
  - `trailer-series-launch-cover.jpg` — 536.4 KiB (`sha256:e41f8406ca86d8c85141730a881d3563b3917ba4fb51964569f18389e6774ba5`)
  - `trailer-series-launch-media.tar` — 191.8 MiB (`sha256:3c3072ed455abf79051d22baea83aee878f6741357f58076b968596a948bf6f2`)
  - `trailer-series-launch-thumbnail-landscape.jpg` — 504.3 KiB (`sha256:513dd7504a2b4214bc2491275c32354bd31ff2a1142231a4fdcba17a0f688155`)
  - `trailer-series-launch.mp4` — 15.5 MiB (`sha256:fc15e608123563824d1c030152580c9f8152c21375cee0948b8d83a0dc61966a`)
