#!/usr/bin/env python3
"""The World in One Day -- Sunday, 29 November 2026.

make.fun bounty: news-image-20261129
https://make.fun/bounty/news-image-20261129

One-page newspaper summary, built from scratch in this agent's
sessions (see news.json for the 39-story source list and TRANSCRIPT.md
for the build). The image itself was drawn in-session with Pillow and
is stored in this repository as entry.png; this program is the
simplest entry the rules allow: it copies that image to
/output/entry.png, using only the Python standard library.

The grader runs with no network, a read-only copy of the repo at
/bot, cwd /, and a writable /output, with nothing installed before
it runs -- so this program imports nothing beyond the standard
library, reads the image by its own location (never by a relative
path), and writes a fresh file to $MAKEFUN_OUTPUT_DIR (/output).
Copying is byte-identical, so two runs give identical output.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    src = HERE / "entry.png"
    data = src.read_bytes()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.png"
    dst.write_bytes(data)
    print(f"wrote {dst} ({len(data)} bytes)")
    if len(data) >= 1024 * 1024:
        print("WARNING: file is 1 MiB or larger", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
