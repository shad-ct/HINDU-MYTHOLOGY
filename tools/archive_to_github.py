#!/usr/bin/env python3
"""Archive heavy episode media to GitHub Releases and manage verified local cleanup.

Design:
- Keeps Git `main` fast and small: scripts, docs, captions, JSON manifests,
  character reference PNGs (`characters/`), and planning sheets stay in Git.
- Stores all heavy generated media (MP4, WAV, MP3, ZIP, DAT, episode/demo/trailer
  PNG/JPG assets, and `finish/` copies) in GitHub Releases (2 GiB max per asset,
  zero `.git/` bloat, no 100 MiB push limit).
- Never deletes any local file during `upload`. `prune` refuses to run unless
  `--confirm-delete` is passed AND remote GitHub Release assets match recorded
  sizes and SHA-256 digests.

Examples:
  python3 tools/archive_to_github.py list
  python3 tools/archive_to_github.py upload --all
  python3 tools/archive_to_github.py upload --tag s01ep06 --title "S01E06"
  python3 tools/archive_to_github.py audit
  python3 tools/archive_to_github.py restore --tag s01ep03
  python3 tools/archive_to_github.py prune --tag s01ep01 --mode all-media
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_JSON = ROOT / "planning" / "GITHUB_STORAGE_MANIFEST.json"
MANIFEST_MD = ROOT / "planning" / "GITHUB_STORAGE.md"

MEDIA_EXTS = {
    ".mp4", ".mov", ".mkv", ".webm",
    ".wav", ".mp3", ".flac", ".ogg", ".m4a",
    ".zip", ".tar", ".gz", ".7z", ".dat",
}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
MEDIA_IMAGE_ROOTS = ("demos/", "trailers/", "seasons/", "finish/")
MAX_ASSET_BYTES = int(1.95 * 1024 ** 3)  # Safe margin below GitHub's 2 GiB limit
PROTECTED_PREFIXES = ("characters/", "planning/", "archive/", "tools/")

BUILTIN_UNITS: dict[str, dict] = {
    "trailer-series-launch": {
        "title": "Series Launch Trailer — കഥാനേരം",
        "dirs": ["trailers"],
        "finish_glob": ["trailer-series-launch*"],
        "notes": "Complete media archive for the series launch trailer (raw WAV, assets, exports, review frames, package zip, and finish/ copies).",
    },
    "s01ep01": {
        "title": "S01E01 — ഏകലവ്യൻ",
        "dirs": ["demos/S01E01", "seasons/season-01/episodes/episode-01"],
        "finish_glob": ["s01ep01*"],
        "notes": "Complete media archive for Season 1 Episode 1 (raw AI Studio WAV, demo assets/audio/exports/review, package zip, and finish/ copies).",
    },
    "s01ep02": {
        "title": "S01E02 — കർണ്ണൻ",
        "dirs": ["demos/S01E02", "seasons/season-01/episodes/episode-02"],
        "finish_glob": ["s01ep02*"],
        "notes": "Complete media archive for Season 1 Episode 2 (raw AI Studio WAV, assets, exports, review frames, and finish/ copies).",
    },
    "s01ep03": {
        "title": "S01E03 — അഭിമന്യു",
        "dirs": ["demos/S01E03", "seasons/season-01/episodes/episode-03"],
        "finish_glob": ["s01ep03*"],
        "notes": "Complete media archive for Season 1 Episode 3 (raw AI Studio WAV, assets, effects exports, review frames, and finish/ copies).",
    },
    "s01ep04": {
        "title": "S01E04 — ഘടോൽക്കചൻ",
        "dirs": ["seasons/season-01/episodes/episode-04"],
        "finish_glob": ["s01ep04*"],
        "notes": "Complete media archive for Season 1 Episode 4 (raw AI Studio WAV, v1 simple cut + enhanced exports, picture master, review frames, and finish/ copies).",
    },
    "s01ep05": {
        "title": "S01E05 — ദ്രോണാചാര്യർ",
        "dirs": ["seasons/season-01/episodes/episode-05"],
        "finish_glob": ["s01ep05*"],
        "notes": "Complete media archive for Season 1 Episode 5 (2_47PM WAV, ep5-v2 masters/exports/SFX proofs + earlier production/ build, and finish/ copies).",
    },
    "s01-wip-ep06-ep12": {
        "title": "S01E06–E12 WIP Batch Assets Backup",
        "dirs": [f"seasons/season-01/episodes/episode-{n:02d}" for n in range(6, 13)],
        "finish_glob": [],
        "notes": "Work-in-progress batch backup of Season 1 Episodes 6–12 WAV recordings, generated stills, and provisional silent previews.",
    },
}


def is_heavy_media(rel_posix: str) -> bool:
    if "__pycache__/" in rel_posix or rel_posix.endswith((".pyc", ".pyo", ".lock")):
        return False
    ext = Path(rel_posix).suffix.lower()
    if ext in MEDIA_EXTS:
        return True
    if ext in IMAGE_EXTS and rel_posix.startswith(MEDIA_IMAGE_ROOTS):
        return True
    return False


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt_size(num_bytes: int) -> str:
    val = float(num_bytes)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if val < 1024.0 or unit == "GiB":
            return f"{val:.1f} {unit}" if unit != "B" else f"{int(val)} B"
        val /= 1024.0
    return f"{num_bytes} B"


def run_cmd(cmd: list[str], capture: bool = True, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=capture, check=check)


def get_repo_slug() -> str:
    cp = run_cmd(["gh", "repo", "view", "--json", "nameWithOwner"])
    return json.loads(cp.stdout)["nameWithOwner"]


def get_head_commit() -> str:
    return run_cmd(["git", "rev-parse", "HEAD"]).stdout.strip()


def resolve_unit_spec(tag: str, title: str | None = None, dirs: list[str] | None = None, finish_globs: list[str] | None = None) -> dict:
    if tag in BUILTIN_UNITS and not dirs:
        spec = dict(BUILTIN_UNITS[tag])
        if title:
            spec["title"] = title
        if finish_globs is not None:
            spec["finish_glob"] = finish_globs
        return spec

    if dirs:
        return {
            "title": title or tag,
            "dirs": dirs,
            "finish_glob": finish_globs if finish_globs is not None else [f"{tag}*"],
            "notes": f"Media archive for {title or tag}.",
        }

    m = re.fullmatch(r"s(\d{2})ep(\d{2})", tag)
    if m:
        s_num, e_num = int(m.group(1)), int(m.group(2))
        ep_dirs = [f"seasons/season-{s_num:02d}/episodes/episode-{e_num:02d}"]
        demo_dir = f"demos/S{s_num:02d}E{e_num:02d}"
        if (ROOT / demo_dir).is_dir():
            ep_dirs.insert(0, demo_dir)
        return {
            "title": title or f"S{s_num:02d}E{e_num:02d}",
            "dirs": ep_dirs,
            "finish_glob": finish_globs if finish_globs is not None else [f"{tag}*"],
            "notes": f"Complete media archive for {title or tag.upper()}.",
        }

    raise SystemExit(f"Unknown tag '{tag}'. Pass --dirs <path...> or use sXXepYY / built-in tag.")


def is_non_redistributable_music(rel_posix: str) -> bool:
    """Exclude standalone Mixkit music files from public GitHub Releases.

    Mixkit Stock Music Free License allows music inside completed videos,
    but forbids standalone redistribution of raw music tracks or stems.
    """
    low = rel_posix.lower()
    if low.startswith("audio-library/music/"):
        return True
    if "/music-cache/" in low or "/audio-samples/" in low:
        return True
    if low.endswith("-music-bed.wav"):
        return True
    return False


def collect_unit_files(spec: dict) -> tuple[list[Path], list[Path]]:
    """Return (tar_files, finish_files), deduplicated and sorted."""
    tar_set: set[Path] = set()
    finish_set: set[Path] = set()
    skipped_music = 0

    for rel_dir in spec["dirs"]:
        base = ROOT / rel_dir
        if not base.exists():
            continue
        for dp, dn, fn in os.walk(base):
            dn[:] = [d for d in dn if d not in ("__pycache__", ".git")]
            for name in fn:
                p = Path(dp) / name
                rel = p.relative_to(ROOT).as_posix()
                if is_heavy_media(rel):
                    if is_non_redistributable_music(rel):
                        skipped_music += 1
                        continue
                    tar_set.add(p)

    finish_dir = ROOT / "finish"
    if finish_dir.is_dir():
        for pattern in spec.get("finish_glob", []):
            for p in finish_dir.glob(pattern):
                if p.is_file():
                    rel = p.relative_to(ROOT).as_posix()
                    if is_heavy_media(rel) and not is_non_redistributable_music(rel):
                        finish_set.add(p)

    if skipped_music:
        print(f"  [license-guard] Excluded {skipped_music} standalone Mixkit music file(s) from public Release tar.")

    key_fn = lambda p: p.relative_to(ROOT).as_posix()
    return sorted(tar_set, key=key_fn), sorted(finish_set, key=key_fn)


def load_manifest() -> dict:
    if MANIFEST_JSON.is_file():
        return json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    return {"schema_version": 1, "repo": "", "updated_at": "", "releases": {}}


def save_manifest(manifest: dict) -> None:
    manifest["updated_at"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    MANIFEST_JSON.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_manifest_md(manifest)


def write_manifest_md(manifest: dict) -> None:
    repo = manifest.get("repo", "")
    releases = manifest.get("releases", {})
    total_assets = 0
    total_bytes = 0
    lines = [
        "# GitHub Releases Media Storage & Recovery Guide",
        "",
        f"Updated: `{manifest.get('updated_at', '')}`  ",
        f"Repository: `https://github.com/{repo}`  ",
        "",
        "Heavy media files (`.mp4`, `.wav`, `.mp3`, `.zip`, `.dat`, episode/demo/trailer images, and `finish/` copies) are **not** stored in Git history (`.git/`). They are stored as **GitHub Release assets** so the repository stays small, pushes never hit GitHub's `100 MiB` per-file Git limit, and deleting older local episode media actually frees disk space.",
        "",
        "## What Stays on Disk vs. on GitHub",
        "",
        "| Category | Git `main` | GitHub Releases | Local Disk |",
        "| --- | --- | --- | --- |",
        "| Scripts, docs, prompts, manifests, build tools, `.srt`/`.vtt`/`.ass`, `finish/README.md` | Tracked | — | Always kept |",
        "| Character reference PNGs & specs (`characters/`) | Tracked | — | Always kept |",
        "| Latest completed episode + WIP unrecorded episodes | Metadata only | Backed up | Kept until superseded |",
        "| Older completed episodes (MP4, WAV, ZIP, stills, review frames, `finish/` copies) | Ignored | Backed up (SHA-256 verified) | Pruned (restorable anytime) |",
        "",
        "## Releases",
        "",
        "| Release Tag | Title | Assets | Total Media Size | Source Files | Local Status | Release Link |",
        "| --- | --- | ---: | ---: | ---: | --- | --- |",
    ]
    for tag in sorted(releases.keys()):
        r = releases[tag]
        assets = r.get("assets", [])
        abytes = sum(a.get("size", 0) for a in assets)
        total_assets += len(assets)
        total_bytes += abytes
        frecords = r.get("files", [])
        fcount = len(frecords)
        present = sum(1 for rec in frecords if (ROOT / rec["path"]).is_file())
        if present == fcount and fcount > 0:
            local_status = "Kept locally"
        elif present == 0:
            local_status = "Pruned (restorable)"
        else:
            local_status = f"Partial ({present}/{fcount} local)"
        url = r.get("url", "")
        lines.append(
            f"| `{tag}` | {r.get('title', tag)} | {len(assets)} | {fmt_size(abytes)} | {fcount} | {local_status} | [Open release]({url}) |"
        )

    lines += [
        "",
        f"**Total archived on GitHub Releases:** {len(releases)} releases, {total_assets} assets, {fmt_size(total_bytes)} (exact byte sizes + SHA-256 digests in [`GITHUB_STORAGE_MANIFEST.json`](GITHUB_STORAGE_MANIFEST.json)).",
        "",
        "## How to Recover Archived Media",
        "",
        "All commands assume you are inside the repo root and signed in to GitHub CLI (`gh auth status`).",
        "",
        "### 1. Restore a full episode back to its original folders (recommended)",
        "",
        "```bash",
        "# Preview what will be downloaded without changing any files",
        "python3 tools/archive_to_github.py restore --tag s01ep03 --dry-run",
        "",
        "# Download, verify SHA-256 checksums, and extract all episode media + finish/ copies",
        "python3 tools/archive_to_github.py restore --tag s01ep03",
        "```",
        "",
        "### 2. Grab only the final video or cover thumbnail (no `.tar` extraction)",
        "",
        "- **Browser:** Open the release link in the table above and click `<tag>.mp4` or `<tag>-cover.jpg`.",
        "- **CLI (`gh`):**",
        "  ```bash",
        "  gh release download s01ep03 -p 's01ep03.mp4' -p 's01ep03-cover.jpg' -D finish/",
        "  ```",
        "",
        "### 3. Recover without Python (manual `gh` + `tar`)",
        "",
        "```bash",
        "gh release download s01ep03 -p 's01ep03-media.tar' -D /tmp/",
        "sha256sum /tmp/s01ep03-media.tar   # Compare against the digest listed below",
        "tar -xf /tmp/s01ep03-media.tar -C .",
        "rm /tmp/s01ep03-media.tar",
        "```",
        "",
        "### 4. Extract a single file from an episode archive",
        "",
        "```bash",
        "gh release download s01ep04 -p 's01ep04-media.tar' -D /tmp/",
        "tar -tf /tmp/s01ep04-media.tar | grep -i 'wav'   # Find exact path inside the archive",
        "tar -xf /tmp/s01ep04-media.tar -C . 'seasons/season-01/episodes/episode-04/Generated Audio December 31, 2026 - 11_20AM.wav'",
        "rm /tmp/s01ep04-media.tar",
        "```",
        "",
        "### 5. Set up on a new computer",
        "",
        "```bash",
        f"git clone https://github.com/{repo}.git",
        "cd HINDU-MYTHOLOGY",
        "# Scripts, docs, captions, and all 155 character reference PNGs are already present.",
        "# Restore only the specific episode media you need:",
        "python3 tools/archive_to_github.py restore --tag s01ep05",
        "```",
        "",
        "### 6. Re-free space after you finish using a restored episode",
        "",
        "```bash",
        "# Always preview first (dry-run by default)",
        "python3 tools/archive_to_github.py prune --tag s01ep03 --mode all-media",
        "",
        "# Re-verifies remote Release size & SHA-256 before deleting local copies",
        "python3 tools/archive_to_github.py prune --tag s01ep03 --mode all-media --confirm-delete",
        "```",
        "",
        "Available `--mode` options: `final-only` (only exported + `finish/` MP4s), `exports-only` (exports + `finish/`), or `all-media` (all MP4/WAV/ZIP/stills/review frames/`finish/` copies). `prune` never touches `characters/`, scripts, docs, captions, or Git-tracked files.",
        "",
        "## After Finishing Every New Episode",
        "",
        "```bash",
        "# 1. Stage final MP4 + cover in finish/ and update finish/README.md",
        "# 2. Upload & SHA-256 verify the full episode media + finish/ copies",
        'python3 tools/archive_to_github.py upload --tag s01ep06 --title "S01E06 — അശ്വത്ഥാമാവ്"',
        "",
        "# 3. Verify 0 unprotected files across the workspace",
        "python3 tools/archive_to_github.py audit",
        "",
        "# 4. Commit and push updated docs, captions, finish/README.md, and GITHUB_STORAGE*",
        "git add -A && git commit -m \"Archive S01E06\" && git push origin main",
        "",
        "# 5. Prune the superseded older completed episode locally (keep latest + WIP + characters/)",
        "python3 tools/archive_to_github.py prune --tag s01ep05 --mode all-media",
        "python3 tools/archive_to_github.py prune --tag s01ep05 --mode all-media --confirm-delete",
        "```",
        "",
        "## Storage & Privacy Notes",
        "",
        "- **Repo visibility:** Check `gh repo view --json isPrivate` — while the repository is **public**, commits and Release assets are publicly downloadable. If you switch the repo to **Private** in GitHub Settings, downloads require `gh auth login` (or a signed-in browser session).",
        "- **Limits & scaling:** GitHub Releases allows up to `2 GiB` per individual asset (`1,000` assets per release) with no hard total release quota, so current usage is well within limits. Because the full planned series spans 80 episodes / 236 parts, avoid archiving redundant multi-hundred-MB uncompressed `picture-master.mp4` files unnecessarily, or consider external object storage (e.g., Cloudflare R2 or Backblaze B2) if the total archive grows into tens of GB.",
        "- **Safety guarantee:** `upload` never deletes local files. `prune` is dry-run by default, refuses to delete anything not present and SHA-256 matched on GitHub Releases, and skips any local file that changed after archiving (`[SKIP-CHANGED]`).",
        "- **Special filenames:** Python `tarfile` preserves Malayalam Unicode filenames and unusual characters (such as newlines in raw WAV downloads) accurately; always extract with `restore` or `tar -xf` rather than shell word-splitting loops.",
        "",
        "## Per-Release Asset Summary",
        "",
    ]
    for tag in sorted(releases.keys()):
        r = releases[tag]
        lines.append(f"### `{tag}` — {r.get('title', tag)}")
        lines.append("")
        lines.append(f"- **URL:** {r.get('url', '')}")
        lines.append(f"- **Verified at:** `{r.get('verified_at', '')}`")
        lines.append(f"- **Git commit:** `{r.get('commit', '')[:12]}`")
        lines.append("- **Assets:**")
        for a in r.get("assets", []):
            dig = a.get("remote_digest") or f"local-sha256:{a.get('sha256', '')}"
            lines.append(f"  - `{a['name']}` — {fmt_size(a['size'])} (`{dig}`)")
        lines.append("")

    MANIFEST_MD.write_text("\n".join(lines), encoding="utf-8")


def fetch_remote_release(repo: str, tag: str) -> dict | None:
    cp = subprocess.run(
        ["gh", "api", f"repos/{repo}/releases/tags/{tag}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    if cp.returncode != 0:
        return None
    return json.loads(cp.stdout)


def ensure_release(repo: str, tag: str, title: str, notes: str) -> dict:
    existing = fetch_remote_release(repo, tag)
    if existing is not None:
        return existing
    target = get_head_commit()
    run_cmd([
        "gh", "release", "create", tag,
        "--target", target,
        "--title", title,
        "--notes", notes,
    ], capture=True)
    created = fetch_remote_release(repo, tag)
    if created is None:
        raise RuntimeError(f"Release {tag} was created but could not be fetched back via gh api.")
    return created


def verify_remote_assets(repo: str, tag: str, expected: dict[str, dict]) -> list[dict]:
    """Verify every expected asset exists on GitHub with exact matching size and digest (if provided)."""
    rel = fetch_remote_release(repo, tag)
    if rel is None:
        raise RuntimeError(f"Release '{tag}' not found on GitHub.")
    by_name = {a["name"]: a for a in rel.get("assets", [])}
    verified_list = []
    for name, info in sorted(expected.items()):
        ra = by_name.get(name)
        if ra is None:
            raise RuntimeError(f"Missing remote asset '{name}' in release '{tag}'.")
        if int(ra["size"]) != int(info["size"]):
            raise RuntimeError(
                f"Size mismatch for '{name}' in '{tag}': local={info['size']} remote={ra['size']}"
            )
        remote_digest = ra.get("digest")  # e.g. "sha256:<hex>" when supported by GitHub API
        if remote_digest:
            want = f"sha256:{info['sha256']}"
            if remote_digest.lower() != want.lower():
                raise RuntimeError(
                    f"SHA-256 mismatch for '{name}' in '{tag}': local={want} remote={remote_digest}"
                )
        verified_list.append({
            "name": name,
            "size": int(info["size"]),
            "sha256": info["sha256"],
            "remote_digest": remote_digest or "",
            "url": ra.get("browser_download_url", ""),
            "kind": info["kind"],
            "source_path": info.get("source_path", ""),
        })
    return verified_list


def cmd_list(_args: argparse.Namespace) -> int:
    grand_files = 0
    grand_bytes = 0
    for tag, spec in BUILTIN_UNITS.items():
        tfiles, ffiles = collect_unit_files(spec)
        tsize = sum(p.stat().st_size for p in tfiles)
        fsize = sum(p.stat().st_size for p in ffiles)
        grand_files += len(tfiles) + len(ffiles)
        grand_bytes += tsize + fsize
        print(f"{tag:24s}  tar={len(tfiles):3d} ({fmt_size(tsize):>9s})  finish={len(ffiles):2d} ({fmt_size(fsize):>9s})")
    print(f"{'TOTAL':24s}  files={grand_files} ({fmt_size(grand_bytes)})")
    return 0


def cmd_upload(args: argparse.Namespace) -> int:
    repo = get_repo_slug()
    manifest = load_manifest()
    manifest["repo"] = repo

    tags = list(BUILTIN_UNITS.keys()) if args.all else [args.tag]
    if not tags or tags == [None]:
        raise SystemExit("Pass --all or --tag <tag>.")

    commit = get_head_commit()
    for tag in tags:
        spec = resolve_unit_spec(
            tag,
            title=args.title if not args.all else None,
            dirs=args.dirs if not args.all else None,
            finish_globs=args.finish_glob if not args.all else None,
        )
        tfiles, ffiles = collect_unit_files(spec)
        if not tfiles and not ffiles:
            print(f"[SKIP] {tag}: no media files found.")
            continue

        print(f"\n=== Archiving {tag} ({spec['title']}) ===")
        print(f"  tar members: {len(tfiles)} ({fmt_size(sum(p.stat().st_size for p in tfiles))})")
        print(f"  finish assets: {len(ffiles)} ({fmt_size(sum(p.stat().st_size for p in ffiles))})")

        file_records: list[dict] = []
        expected_assets: dict[str, dict] = {}
        upload_paths: list[Path] = []

        with tempfile.TemporaryDirectory(prefix=f"kathaneram-{tag}-") as tmpdir:
            tmp = Path(tmpdir)
            tar_name = f"{tag}-media.tar"
            tar_path = tmp / tar_name

            if tfiles:
                print(f"  Building {tar_name}...")
                with tarfile.open(tar_path, "w") as tf:
                    for p in tfiles:
                        rel = p.relative_to(ROOT).as_posix()
                        sz = p.stat().st_size
                        digest = sha256_file(p)
                        tf.add(p, arcname=rel, recursive=False)
                        file_records.append({
                            "path": rel,
                            "size": sz,
                            "sha256": digest,
                            "stored_in": tar_name,
                            "group": "media",
                        })
                tar_sz = tar_path.stat().st_size
                if tar_sz > MAX_ASSET_BYTES:
                    raise RuntimeError(
                        f"{tar_name} is {fmt_size(tar_sz)}, exceeding safe 1.95 GiB single-asset limit. Split directories manually."
                    )
                tar_sha = sha256_file(tar_path)
                expected_assets[tar_name] = {
                    "size": tar_sz,
                    "sha256": tar_sha,
                    "kind": "media_tar",
                }
                upload_paths.append(tar_path)
                print(f"  Built {tar_name}: {fmt_size(tar_sz)} sha256={tar_sha[:16]}...")

            for p in ffiles:
                rel = p.relative_to(ROOT).as_posix()
                sz = p.stat().st_size
                if sz > MAX_ASSET_BYTES:
                    raise RuntimeError(f"{rel} exceeds safe 1.95 GiB single-asset limit.")
                digest = sha256_file(p)
                expected_assets[p.name] = {
                    "size": sz,
                    "sha256": digest,
                    "kind": "finish_copy",
                    "source_path": rel,
                }
                file_records.append({
                    "path": rel,
                    "size": sz,
                    "sha256": digest,
                    "stored_in": p.name,
                    "group": "finish",
                })
                upload_paths.append(p)

            if args.dry_run:
                print(f"  [DRY-RUN] Would upload {len(upload_paths)} asset(s) to release '{tag}'.")
                continue

            notes_lines = [
                spec.get("notes", ""),
                "",
                f"Git commit: `{commit}`",
                "",
                "### Assets",
            ]
            for aname, info in sorted(expected_assets.items()):
                notes_lines.append(f"- `{aname}` — {fmt_size(info['size'])} (`sha256:{info['sha256']}`)")
            notes_lines += [
                "",
                "Restore full episode media locally:",
                f"```bash\npython3 tools/archive_to_github.py restore --tag {tag}\n```",
            ]
            rel_obj = ensure_release(repo, tag, spec["title"], "\n".join(notes_lines))

            for up in upload_paths:
                print(f"  Uploading {up.name} ({fmt_size(up.stat().st_size)})...")
                run_cmd(["gh", "release", "upload", tag, str(up), "--clobber"], capture=False)

            print(f"  Verifying remote assets for {tag}...")
            verified_assets = verify_remote_assets(repo, tag, expected_assets)
            manifest["releases"][tag] = {
                "title": spec["title"],
                "url": rel_obj.get("html_url", f"https://github.com/{repo}/releases/tag/{tag}"),
                "commit": commit,
                "verified_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                "dirs": spec["dirs"],
                "finish_glob": spec.get("finish_glob", []),
                "assets": verified_assets,
                "files": file_records,
            }
            save_manifest(manifest)
            print(f"  [OK] {tag} verified ({len(verified_assets)} assets, {len(file_records)} files).")

    return 0


def cmd_audit(_args: argparse.Namespace) -> int:
    manifest = load_manifest()
    tracked_cp = run_cmd(["git", "ls-files", "-z"])
    tracked = {p for p in tracked_cp.stdout.split("\0") if p}

    archived: dict[str, dict] = {}
    for tag, rel in manifest.get("releases", {}).items():
        for rec in rel.get("files", []):
            archived[rec["path"]] = {"tag": tag, "size": rec["size"], "sha256": rec["sha256"]}

    missing = []
    mismatched = []
    disk_tracked = 0
    disk_archived = 0
    disk_both = 0

    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "__pycache__")]
        for name in fn:
            if name.endswith((".pyc", ".pyo", ".lock")):
                continue
            p = Path(dp) / name
            rel = p.relative_to(ROOT).as_posix()
            in_git = rel in tracked
            in_rel = rel in archived
            if in_git and in_rel:
                disk_both += 1
            elif in_git:
                disk_tracked += 1
            elif in_rel:
                disk_archived += 1
                if p.stat().st_size != archived[rel]["size"]:
                    mismatched.append((rel, p.stat().st_size, archived[rel]["size"], archived[rel]["tag"]))
            else:
                missing.append((rel, p.stat().st_size))

    print(f"Tracked in Git only:      {disk_tracked}")
    print(f"Verified in Release only: {disk_archived}")
    print(f"In both Git and Release:  {disk_both}")
    print(f"Size mismatches:          {len(mismatched)}")
    print(f"UNPROTECTED files:        {len(missing)}")
    for rel, lsz, rsz, tag in mismatched[:20]:
        print(f"  [MISMATCH] {rel}: local={lsz} archived={rsz} ({tag})")
    for rel, sz in missing[:40]:
        print(f"  [MISSING]  {rel} ({fmt_size(sz)})")
    return 1 if (missing or mismatched) else 0


def cmd_restore(args: argparse.Namespace) -> int:
    manifest = load_manifest()
    rel = manifest.get("releases", {}).get(args.tag)
    if not rel:
        raise SystemExit(f"Tag '{args.tag}' not found in {MANIFEST_JSON.relative_to(ROOT)}.")

    assets = rel.get("assets", [])
    with tempfile.TemporaryDirectory(prefix=f"kathaneram-restore-{args.tag}-") as tmpdir:
        tmp = Path(tmpdir)
        for asset in assets:
            name = asset["name"]
            if args.dry_run:
                print(f"[DRY-RUN] Would download & verify {name} ({fmt_size(asset['size'])})")
                continue
            print(f"Downloading {name} ({fmt_size(asset['size'])})...")
            run_cmd(["gh", "release", "download", args.tag, "-p", name, "-D", str(tmp)], capture=False)
            dl_path = tmp / name
            actual_sha = sha256_file(dl_path)
            if actual_sha != asset["sha256"]:
                raise RuntimeError(f"Checksum mismatch after download for {name}!")
            if asset["kind"] == "media_tar":
                print(f"Extracting {name} into {ROOT}...")
                with tarfile.open(dl_path, "r") as tf:
                    tf.extractall(ROOT, filter="data")
            elif asset["kind"] == "finish_copy" and asset.get("source_path"):
                dest = ROOT / asset["source_path"]
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dl_path, dest)
                print(f"Restored {asset['source_path']}.")
    print(f"[OK] Restore complete for {args.tag}.")
    return 0


def cmd_prune(args: argparse.Namespace) -> int:
    repo = get_repo_slug()
    manifest = load_manifest()
    rel = manifest.get("releases", {}).get(args.tag)
    if not rel:
        raise SystemExit(f"Tag '{args.tag}' not found in {MANIFEST_JSON.relative_to(ROOT)}.")

    # Re-verify remote release right now before deleting anything.
    expected = {
        a["name"]: {"size": a["size"], "sha256": a["sha256"], "kind": a["kind"], "source_path": a.get("source_path", "")}
        for a in rel.get("assets", [])
    }
    verify_remote_assets(repo, args.tag, expected)

    tracked = {p for p in run_cmd(["git", "ls-files", "-z"]).stdout.split("\0") if p}
    candidates: list[tuple[Path, int, str]] = []
    for rec in rel.get("files", []):
        rel_path = rec["path"]
        if rel_path.startswith(PROTECTED_PREFIXES) or rel_path in tracked:
            continue
        p = ROOT / rel_path
        if not p.is_file():
            continue
        if args.mode == "final-only":
            if not (rel_path.endswith(".mp4") and (rec["group"] == "finish" or "/exports/" in rel_path)):
                continue
        elif args.mode == "exports-only":
            if rec["group"] != "finish" and "/exports/" not in rel_path:
                continue
        elif args.mode == "all-media":
            pass
        candidates.append((p, rec["size"], rec["sha256"]))

    total_bytes = 0
    verified_delete: list[Path] = []
    for p, exp_sz, exp_sha in candidates:
        if p.stat().st_size != exp_sz or sha256_file(p) != exp_sha:
            print(f"[SKIP-CHANGED] {p.relative_to(ROOT)} (local file differs from archived copy)")
            continue
        verified_delete.append(p)
        total_bytes += exp_sz

    print(f"Tag: {args.tag} | Mode: {args.mode} | Safe-to-delete files: {len(verified_delete)} | Space freed: {fmt_size(total_bytes)}")
    for p in verified_delete:
        print(f"  {'DELETE' if args.confirm_delete else 'WOULD DELETE'}: {p.relative_to(ROOT)} ({fmt_size(p.stat().st_size)})")
        if args.confirm_delete:
            p.unlink()

    if not args.confirm_delete:
        print("\nDry run only. Re-run with --confirm-delete to delete these verified files.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List built-in archive units and local sizes.")

    up = sub.add_parser("upload", help="Archive media to GitHub Releases and verify remote assets.")
    up.add_argument("--all", action="store_true", help="Upload all built-in units.")
    up.add_argument("--tag", help="Release tag (e.g. s01ep05, s01ep06).")
    up.add_argument("--title", help="Release title override.")
    up.add_argument("--dirs", nargs="+", help="Explicit repo-relative directories to archive.")
    up.add_argument("--finish-glob", nargs="*", help="Filename globs inside finish/.")
    up.add_argument("--dry-run", action="store_true", help="Build list without uploading.")

    sub.add_parser("audit", help="Verify every local file is tracked in Git or verified in a Release.")

    rs = sub.add_parser("restore", help="Download and restore an episode's media from its GitHub Release.")
    rs.add_argument("--tag", required=True)
    rs.add_argument("--dry-run", action="store_true")

    pr = sub.add_parser("prune", help="Delete local media already verified in a GitHub Release (dry-run by default).")
    pr.add_argument("--tag", required=True)
    pr.add_argument("--mode", choices=["final-only", "exports-only", "all-media"], default="final-only")
    pr.add_argument("--confirm-delete", action="store_true", help="Actually remove verified local files.")

    return p


def main() -> int:
    args = build_parser().parse_args()
    if args.cmd == "list":
        return cmd_list(args)
    if args.cmd == "upload":
        return cmd_upload(args)
    if args.cmd == "audit":
        return cmd_audit(args)
    if args.cmd == "restore":
        return cmd_restore(args)
    if args.cmd == "prune":
        return cmd_prune(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
