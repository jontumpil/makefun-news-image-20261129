"""Entrypoint for the Sunday 29 November 2026 news-image entry.

Builds one newspaper front page from the verified story data, checks
the PNG against the size limits, and writes entry.png ONLY into the
directory named by MAKEFUN_OUTPUT_DIR (default /output).  Nothing is
written beside this file, which matters because the grader runs the
program read-only as user nobody.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import stories
import draw_frontpage

MAX_BYTES = 1048576
MAX_SIDE = 1024


def main():
    counts = stories.check()
    png = draw_frontpage.build_page(stories.STORIES)
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "output is not a PNG"
    assert len(png) <= MAX_BYTES, "PNG too large: %d bytes" % len(png)
    assert draw_frontpage.WIDTH <= MAX_SIDE
    assert draw_frontpage.HEIGHT <= MAX_SIDE
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(png)
    print("stories=%d regions=%d fields=%d bytes=%d -> %s" % (
        counts[0], counts[1], counts[2], len(png), out_path))


if __name__ == "__main__":
    main()
