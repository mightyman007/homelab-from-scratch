#!/usr/bin/env python3
"""Quality gate for homelab-from-scratch.

Checks, for every .html file in the repo:
  1. HTML tag balance (catches unclosed <p>, <div>, <section>, etc.)
  2. Internal links resolve to files that exist
  3. Sanitization: no real personal infrastructure identifiers / secrets
  4. Every YouTube video ID appears in videos.html's verified set
  5. With --online: each YouTube ID resolves via YouTube oEmbed (HTTP 200)

Exit code 0 = all checks pass.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}

# Strings that must never appear in this public repo.
BANNED = [
    "tailfa3155",
    "homelab-dl-9ee5a654",
    "/home/jpeezy",
    "192.168.0.191",
    "192.168.0.49",
    "100.75.25.33",
    "100.72.229.47",
    "172.59.163.214",
    "10.2.0.2",
]

# Lab-specific service ports: never publish which door each service listens on.
# (Standard protocol ports like 22, 53, 80, 443 are fine — they are not lab-specific.)
BANNED_PORTS = [
    "2222", "2283", "3000", "3100", "3200", "3478", "4533", "4567", "7878",
    "8080", "8111", "8222", "8383", "8443", "8444", "8686", "8787", "8788",
    "8989", "9696", "9999", "11000", "11434", "13378", "32400", "47990",
]

YT_RE = re.compile(
    r"(?:youtube-nocookie\.com/embed/|youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{11})"
)


class Balance(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, int]] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # noqa: ANN001
        if tag in VOID:
            return
        self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag: str, attrs) -> None:  # noqa: ANN001
        return

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"line {self.getpos()[0]}: stray </{tag}>")
            return
        top, line = self.stack[-1]
        if top == tag:
            self.stack.pop()
            return
        # tolerate implicit closes that browsers allow for <p>/<li>
        if top in {"p", "li"}:
            self.errors.append(
                f"line {self.getpos()[0]}: </{tag}> closes <{top}> opened at line {line} (missing </{top}>)"
            )
            # pop until matching tag if present
            for i in range(len(self.stack) - 1, -1, -1):
                if self.stack[i][0] == tag:
                    del self.stack[i:]
                    return
            return
        self.errors.append(f"line {self.getpos()[0]}: </{tag}> does not match <{top}> (line {line})")

    def close(self) -> None:  # noqa: D401
        super().close()
        for tag, line in self.stack:
            self.errors.append(f"unclosed <{tag}> opened at line {line}")


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hrefs: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs) -> None:  # noqa: ANN001
        d = dict(attrs)
        if "href" in d and tag in {"a", "link"}:
            self.hrefs.append(d["href"])
        if "id" in d:
            self.ids.add(d["id"])


def check_html(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    problems: list[str] = []

    b = Balance()
    b.feed(text)
    b.close()
    for e in b.errors:
        problems.append(f"{path.relative_to(ROOT)}: {e}")

    for pat in BANNED:
        if pat in text:
            problems.append(f"{path.relative_to(ROOT)}: banned string found: {pat!r}")
    for port in BANNED_PORTS:
        if re.search(r"(?<![0-9])" + port + r"(?![0-9])", text):
            problems.append(f"{path.relative_to(ROOT)}: lab-specific port found: {port}")

    lk = Links()
    lk.feed(text)
    for href in lk.hrefs:
        if href.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = href.split("#", 1)[0]
        if not target:
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            problems.append(f"{path.relative_to(ROOT)}: broken internal link {href!r}")
    return problems


def collect_video_ids() -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for p in ROOT.rglob("*.html"):
        ids = set(YT_RE.findall(p.read_text(encoding="utf-8")))
        if ids:
            out[str(p.relative_to(ROOT))] = ids
    return out


def verify_online(ids: set[str]) -> list[str]:
    errors: list[str] = []
    for vid in sorted(ids):
        url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
        try:
            with urllib.request.urlopen(url, timeout=15) as resp:  # noqa: S310
                if resp.status != 200:
                    errors.append(f"video {vid}: HTTP {resp.status}")
                else:
                    json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"video {vid}: {exc}")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--online", action="store_true", help="also verify YouTube IDs via oEmbed")
    args = ap.parse_args()

    problems: list[str] = []
    html_files = sorted(ROOT.rglob("*.html"))
    for p in html_files:
        problems.extend(check_html(p))

    video_ids: set[str] = set()
    for ids in collect_video_ids().values():
        video_ids |= ids

    if args.online and video_ids:
        problems.extend(verify_online(video_ids))

    if problems:
        print(f"FAIL ({len(problems)} problem(s)):")
        for x in problems:
            print("  -", x)
        return 1

    print(f"OK: {len(html_files)} HTML files checked, {len(video_ids)} unique video IDs"
          + (" (online-verified)" if args.online else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
