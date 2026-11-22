"""Standalone, printable HTML version of the AI Visibility Map."""

import html
import json
from pathlib import Path

import framework as fw

TEMPLATE = Path(__file__).with_name("map_template.html")

ABBR = {"On-premises": "On-prem", "Cloud platforms": "Cloud", "SaaS - Internal": "SaaS-Internal",
        "SaaS - External / Shadow": "SaaS-External", "Multiple": "Multiple"}
LEGEND_COLOR = {"Full": "--full", "Partial": "--part", "None": "--none", "Unknown": "--unk"}

e = html.escape


def _cells(i, num, sigs, prefill):
    out = []
    for j, sig in enumerate(sigs):
        k = f"{i + 1}{j + 1}"
        tool, cov = prefill.get((num, j), ("", "Unknown"))
        cls = " seeded" if tool and not tool.startswith("?") else (" cand" if tool else "")
        out.append(
            f'    <div class="cell"><div class="sig">{e(sig)}</div>\n'
            f'      <div class="row2"><div class="tool{cls}" data-k="c{k}" contenteditable="true" '
            f'data-ph="visibility tool">{e(tool)}</div>'
            f'<select class="st" data-k="s{k}" data-v="{cov}" data-init="{cov}" '
            f'aria-label="Coverage"></select></div></div>')
    return "\n".join(out)


def build(v, path):
    blocks = []
    for i, (num, title, q, sigs) in enumerate(fw.BLOCKS):
        gov = " gov" if num == "GOV" else ""
        blocks.append(f'    <div class="rh{gov}"><div class="n">{num}</div><div class="t">{e(title)}</div>\n'
                      f'      <div class="q">{e(q)}</div></div>\n{_cells(i, num, sigs, v["prefill"])}')

    heads = "\n".join(
        f'    <div class="ch{" ext" if i == len(fw.ENVS) - 1 else ""}">{e(n)}<small>{e(s)}</small></div>'
        for i, (n, s) in enumerate(fw.ENVS))

    reg = "\n".join("      <tr>" + "".join(f"<td>{e(c)}</td>" for c in r[:9]) + "</tr>" for r in v["register"])

    labels = {n: n for n, _t, _q, _s in fw.BLOCKS}
    if v["gaps"]:
        gaps = "\n".join(
            f'      <div class="gapline"><span class="k">{i}.</span>'
            f'<input class="tool" data-k="g{i}" value="{e(g[0], quote=True)}" aria-label="Blind spot {i}">'
            f'<input class="tool tag" data-k="g{i}t" value="{e(labels.get(g[1], g[1]) + " / " + ABBR.get(g[2], g[2]), quote=True)}" aria-label="Row and environment">'
            f'<input class="tool own" data-k="g{i}o" placeholder="owner" aria-label="Owner"></div>'
            for i, g in enumerate(v["gaps"], start=1))
    else:
        gaps = "\n".join(
            f'      <div class="gapline"><span class="k">{i}.</span>'
            f'<input class="tool" data-k="g{i}" placeholder="blind spot" aria-label="Blind spot {i}">'
            f'<input class="tool tag" data-k="g{i}t" placeholder="row / environment" aria-label="Row and environment">'
            f'<input class="tool own" data-k="g{i}o" placeholder="owner" aria-label="Owner"></div>'
            for i in range(1, 9))

    decisions = v["decisions"] or [""] * 5
    dec = "\n".join(
        f'    <div class="gapline"><span class="k">{i}.</span>'
        f'<input class="tool" data-k="d{i}" value="{e(d, quote=True)}" placeholder="decision" aria-label="Decision {i}">'
        f'<input class="tool own" data-k="d{i}o" placeholder="owner" aria-label="Owner"></div>'
        for i, d in enumerate(decisions, start=1))

    legend = "\n".join(
        f'      <span><i class="sw" style="background:var({LEGEND_COLOR[s]})"></i> <b>{s}</b>: {e(m.lower())}</span>'
        for s, m in fw.COVERAGE)

    if v["scope"]:
        scope = e(v["scope"])
    else:
        scope = f'<span class="tool" data-k="scope" contenteditable="true" data-ph="{e(fw.BLANK_SCOPE, quote=True)}"></span>'

    banner = f'  <div class="banner">{e(v["banner"])}</div>' if v["banner"] else ""
    title = f"{fw.TITLE}: {v['label']}"
    out = (TEMPLATE.read_text(encoding="utf-8")
           .replace("<!--DOCTITLE-->", e(title))
           .replace("<!--BARTITLE-->", e(title))
           .replace("<!--BANNER-->", banner)
           .replace("<!--SUB-->", e(f"{v['subtitle']} | {fw.TAGLINE}"))
           .replace("<!--VERSION-->", e(v["version"], quote=True))
           .replace("<!--SCOPE-->", scope)
           .replace("<!--HOWTO-->", e(fw.HOW_TO_USE))
           .replace("<!--AXIS-->", e(fw.COLUMN_AXIS))
           .replace("<!--HEADS-->", heads)
           .replace("<!--BLOCKS-->", "\n\n".join(blocks))
           .replace("<!--LEGEND-->", legend)
           .replace("<!--TOOLRULE-->", e(fw.TOOL_RULE + " " + fw.CANDIDATE_RULE))
           .replace("<!--MEANS-->", e(fw.COVERAGE_MEANS))
           .replace("<!--SIEMRULE-->", e(fw.SIEM_RULE))
           .replace("<!--REGISTER-->", reg)
           .replace("<!--GAPS-->", gaps)
           .replace("<!--DECISIONS-->", dec)
           .replace("<!--FOOTER-->", e(f"{fw.FOOTER} | framework v{fw.VERSION}"))
           .replace("<!--KEY-->", f"ai-visibility-map-{v['slug']}-v1")
           .replace("<!--STATES-->", json.dumps(fw.STATES))
           .replace("<!--REGROWS-->", str(2 if v["register"] else 10)))
    if "<!--" in out:
        raise SystemExit(f"unfilled placeholder in {path}")
    Path(path).write_text(out, encoding="utf-8")
