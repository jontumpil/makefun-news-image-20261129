"""Entry point: render THE WORLD IN ONE DAY (29 Nov 2026) to entry.png.

Writes only to the directory named by MAKEFUN_OUTPUT_DIR (default
"/output"), never to the repository. Deterministic: two runs produce
byte-identical output. Standard library only.
"""

import os
import sys

# The grader runs with `python3 -P`, which does not put the script's own
# directory on sys.path, so add it explicitly for the sibling modules.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import draw_frontpage
import stories


def main():
    # Validate the dataset first so a bad story fails loudly, before any
    # rendering work, and the grader never receives a half-drawn page.
    stories.self_check()
    data = draw_frontpage.render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes)" % (out_path, len(data)))


if __name__ == "__main__":
    main()
