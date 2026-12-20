"""Sync a project's timeline.json and media assets into studio-web/ for instant Remotion Studio hot-reload."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from common import STUDIO_WEB_DIR, get_project_dir, load_timeline


def sync_project(project_slug: str) -> None:
    proj = get_project_dir(project_slug)
    tl = load_timeline(project_slug)
    if not tl:
        raise FileNotFoundError(f"No timeline.json found in {proj}")

    public_proj = STUDIO_WEB_DIR / "public" / "projects" / project_slug
    public_proj.mkdir(parents=True, exist_ok=True)

    for folder in ("inbox", "media_processed"):
        src_dir = proj / folder
        dst_dir = public_proj / folder
        if src_dir.exists():
            dst_dir.mkdir(parents=True, exist_ok=True)
            for item in src_dir.iterdir():
                if item.is_file():
                    target = dst_dir / item.name
                    if not target.exists() or item.stat().st_mtime > target.stat().st_mtime:
                        shutil.copy2(item, target)

    tl["publicBase"] = f"projects/{project_slug}"
    active_path = STUDIO_WEB_DIR / "src" / "active-timeline.json"
    active_path.parent.mkdir(parents=True, exist_ok=True)
    active_path.write_text(json.dumps(tl, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Synced '{project_slug}' -> {active_path} (Remotion Studio will hot-reload)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync project timeline & assets to Remotion Studio.")
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    sync_project(args.project)


if __name__ == "__main__":
    main()
