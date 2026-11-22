#!/usr/bin/env python3
"""The AI Visibility Map, by Blue Marshall.

Regenerates the blank template (template/) and the Northbridge example (fictional,
examples/northbridge/) from src/framework.py and src/example_northbridge.py:

    python3 build.py

Needs openpyxl (see requirements.txt). No network access.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src"))

import framework as fw  # noqa: E402
import example_northbridge as nb  # noqa: E402
import build_html  # noqa: E402
import build_md  # noqa: E402
import build_xlsx  # noqa: E402

BASENAME = "ai-visibility-map"

VARIANTS = [
    {
        "slug": "template", "label": "blank template", "out": HERE / "template",
        "subtitle": "Your organisation", "version": "v0.1", "banner": "", "scope": "",
        "prefill": {}, "register": [], "gaps": [], "decisions": [],
    },
    {
        "slug": nb.SLUG, "label": f"{nb.NAME} (fictional example)", "out": HERE / "examples" / nb.SLUG,
        "subtitle": nb.SUBTITLE, "version": nb.VERSION, "banner": nb.BANNER, "scope": nb.SCOPE,
        "prefill": nb.PREFILL, "register": nb.REGISTER, "gaps": nb.GAPS, "decisions": nb.DECISIONS,
    },
]


def check(v):
    """Catch data mistakes before they reach a file."""
    nums = {n for n, _t, _q, _s in fw.BLOCKS}
    for (num, j), (_tool, cov) in v["prefill"].items():
        assert num in nums and 0 <= j < len(fw.ENVS), f"bad prefill key {(num, j)}"
        assert cov in fw.STATES, f"bad coverage {cov!r} at {(num, j)}"
    for g in v["gaps"]:
        assert g[1] in nums, f"bad gap row {g[1]!r}"
        assert g[2] in fw.ENV_LABELS, f"bad gap environment {g[2]!r}"
    for r in v["register"]:
        assert r[3] in fw.ENV_LABELS, f"bad register environment {r[3]!r}"


def main():
    for block in fw.BLOCKS:
        assert len(block[3]) == len(fw.ENVS), f"row {block[0]} needs one entry per environment"
    for v in VARIANTS:
        check(v)
        v["out"].mkdir(parents=True, exist_ok=True)
        for ext, builder in (("xlsx", build_xlsx), ("md", build_md), ("html", build_html)):
            path = v["out"] / f"{BASENAME}.{ext}"
            builder.build(v, path)
            print("built", path.relative_to(HERE))


if __name__ == "__main__":
    main()
