"""Markdown version of the AI Visibility Map: fillable tables that render on GitHub."""

from pathlib import Path

import framework as fw

SHORT_ENVS = [lbl for lbl in fw.ENV_LABELS if lbl != "Multiple"]


def cell(text):
    return str(text or "").replace("|", "\\|").replace("\n", " ").strip()


def row(values):
    return "| " + " | ".join(cell(v) for v in values) + " |"


def table(headers, rows):
    lines = [row(headers), "|" + "|".join("---" for _ in headers) + "|"]
    lines += [row(r) for r in rows]
    return "\n".join(lines)


def build(v, path):
    out = [f"# {fw.TITLE}: {v['label']}", ""]
    if v["banner"]:
        out += [f"> **{v['banner']}**", ""]
    out += [f"{fw.TAGLINE}.", "",
            table(["Field", "Value"], [["Prepared by", ""], ["Date", ""], ["Version", v["version"]]]), "",
            f"**Scope:** {v['scope'] or '_' + fw.BLANK_SCOPE + '_'}", "",
            "## How to use", "",
            f"{fw.HOW_TO_USE} {fw.COVERAGE_MEANS}", "",
            fw.COLUMN_AXIS, "",
            f"- {fw.TOOL_RULE}",
            f"- {fw.CANDIDATE_RULE}", ""]

    # Coverage at a glance
    glance = []
    for num, title, _q, _s in fw.BLOCKS:
        glance.append([f"{num} {title}"] +
                      [v["prefill"].get((num, j), (None, "Unknown"))[1] for j in range(len(fw.ENVS))])
    out += ["## Coverage at a glance", "",
            table(["AI asset class"] + SHORT_ENVS, glance), ""]

    # The map, one table per asset class
    out += ["## The map", ""]
    for num, title, question, sigs in fw.BLOCKS:
        rows = []
        for j, sig in enumerate(sigs):
            tool, cov = v["prefill"].get((num, j), ("", "Unknown"))
            rows.append([SHORT_ENVS[j], sig, tool, cov])
        out += [f"### {num} {title}", "", f"_{question}_", "",
                table(["Environment", "What to look for", "Visibility tool(s)", "Coverage"], rows), ""]

    # Tool register
    reg_rows = [r[:9] for r in v["register"]] + [[""] * 9 for _ in range(2 if v["register"] else 6)]
    out += ["## Tool register", "",
            f"One row per tool that gives you AI visibility today. {fw.SIEM_RULE}", "",
            table(["Tool / product", "Vendor", "Type of signal", "Environment", "Map rows covered", "Depth",
                   "Logs to SIEM", "Known blind spot / gap", "Owner"], reg_rows), ""]

    # Gaps
    labels = {n: f"{n} {t}" for n, t, _q, _s in fw.BLOCKS}
    gap_rows = [[i, g[0], labels.get(g[1], g[1])] + list(g[2:]) for i, g in enumerate(v["gaps"], start=1)]
    gap_rows += [[len(gap_rows) + k, "", "", "", "", "", "", ""] for k in range(1, 3 if v["gaps"] else 7)]
    out += ["## Blind spots to close", "",
            "Every None and every empty cell on the map becomes a gap with an owner and a target date.", "",
            table(["#", "Gap / blind spot", "AI asset class", "Environment", "Proposed tool or approach", "Owner",
                   "Target date", "Status"], gap_rows), ""]

    # Decisions
    decisions = v["decisions"] or [""] * 5
    out += ["## Decisions requested", "",
            table(["#", "Decision", "Owner", "By when"],
                  [[i, d, "", ""] for i, d in enumerate(decisions, start=1)]), ""]

    # How to score
    out += ["## How to score", "",
            table(["Coverage", "Meaning"], fw.COVERAGE), "",
            f"- {fw.TOOL_RULE}",
            f"- {fw.CANDIDATE_RULE}",
            f"- {fw.COVERAGE_MEANS}",
            f"- {fw.SIEM_RULE}",
            f"- {fw.SCORE_RULE}", "",
            table(["Depth", "Meaning"], fw.DEPTH), "",
            "### Steps", ""]
    out += [f"{n}. **{s}.** {d}" for n, (s, d) in enumerate(fw.STEPS, start=1)]
    out += ["", "---", "", f"{fw.FOOTER} | framework v{fw.VERSION}", ""]
    Path(path).write_text("\n".join(out), encoding="utf-8")
