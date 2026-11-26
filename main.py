#!/usr/bin/env python3
"""Grader entry for news-image-20261125 (trial b91, NUMBERS angle).

Stdlib only (os + shutil): copies the pre-rendered front page
(entry.png, built at build time by gen.py) into the grader output
directory. No image library is imported here on purpose.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    # sanity: the copy must be byte-identical to the shipped render
    assert os.path.getsize(dst) == os.path.getsize(src), "copy size mismatch"
    print("wrote", dst)


if __name__ == "__main__":
    main()
