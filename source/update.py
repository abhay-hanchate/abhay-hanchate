"""Redraw the tree for today's contribution count and put the number in the README.

    python source/update.py 1334 out
"""

import re
import sys
from pathlib import Path

import tree

README = Path(__file__).resolve().parent.parent / "README.md"


def sentence(contributions):
    # In the README this must not start the line: GitHub shows raw ** after a leading comment.
    birds, each = tree.flock_size(contributions)
    share = "every contribution" if each == 1 else f"every {each} contributions"
    return f"**{birds:,} birds**, one for {share} I made in the past year."


if __name__ == "__main__":
    contributions, out = int(sys.argv[1]), Path(sys.argv[2])
    text = README.read_text(encoding="utf-8")
    text, found = re.subn(r"(<!--birds-->).*?(<!--/birds-->)",
                          lambda m: m[1] + sentence(contributions) + m[2], text, flags=re.S)
    if found != 1:
        sys.exit("README.md needs exactly one <!--birds--> ... <!--/birds--> pair")
    tree.main(contributions, out)
    README.write_text(text, encoding="utf-8", newline="\n")
