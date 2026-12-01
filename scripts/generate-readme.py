#!/usr/bin/env python3
"""Generate profile README.md from config.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.json"
OUT_PROFILE = ROOT / "dist" / "profile" / "README.md"


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text())


def normalize_url(url: str) -> str:
    if url.startswith(("http://", "https://")):
        return url
    return f"https://{url}"


def render_readme(cfg: dict) -> str:
    p = cfg["profile"]
    links = p["links"]
    summary = p.get("summary") or p.get("tagline", "")
    lines = [
        f"# Hi, I'm {p['name']}",
        "",
        f"**{p['title']}** — {summary}",
        "",
        f"Based in **{p['location']}**.",
        "",
        f"- [GitHub]({normalize_url(links['github'])})",
        f"- [Portfolio]({normalize_url(links['portfolio'])})",
        f"- [LinkedIn]({normalize_url(links['linkedin'])})",
        "",
        "---",
        "",
        "## What I'm Up To",
        "",
        f"I'm currently focused on the **{cfg['spotlight']['name']}**. This is a {cfg['spotlight']['description']}.",
        "",
        "---",
        "",
        "## What I've Done",
        "",
    ]

    # Top projects only; bump the slice when a third lands in config
    for project in cfg["projects"][:2]:
        lines.append(f"- **{project['name']}**")
        lines.append(f"  - This is a {project['description']}.")
        lines.append("")

    return "\n".join(lines)


def main() -> None:
    cfg = load_config()
    OUT_PROFILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_PROFILE.write_text(render_readme(cfg))
    print(f"Wrote {OUT_PROFILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
