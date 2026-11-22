"""Excel version of the AI Visibility Map (adapted from the original training workbook)."""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
from openpyxl.utils import get_column_letter

import framework as fw

# Neutral palette with a teal accent
BAND, BAND2 = "0F4C55", "0B2B33"
ACCENT, ACCENT2 = "C77D1A", "A8620F"     # amber: the external / shadow column
GOLD = "C9A63C"
INK, INK2, INK3 = "1B2733", "3F5162", "6B7787"
LINE = "CFD9E2"
FULLBG, PARTBG, NONEBG, UNKBG = "ECF2E1", "FAF3DC", "FBE9E3", "EEF1F4"
FULLTX, PARTTX, NONETX, UNKTX = "4E6B22", "8A6D0B", "B5551F", "5A6166"
INPUTBG = "EAF4FC"
BANNERBG, BANNERTX = "FFF1D6", "7A4A00"
F = "Arial"

NENV = len(fw.ENVS)
LAST = 2 + NENV
LASTL = get_column_letter(LAST)

thin = Side(style="thin", color=LINE)
box = Border(left=thin, right=thin, top=thin, bottom=thin)


def _fill(color):
    return PatternFill("solid", start_color=color)


def _banner(ws, row, text, last_col):
    c = ws.cell(row, 1, text)
    c.font = Font(name=F, size=10, bold=True, color=BANNERTX)
    c.alignment = Alignment(vertical="center")
    for col in range(1, last_col + 1):
        ws.cell(row, col).fill = _fill(BANNERBG)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=last_col)
    ws.row_dimensions[row].height = 20


def build(v, path):
    """v: variant dict (see build.py). Writes one .xlsx to path."""
    wb = Workbook()

    # ------------------------------ Lists ------------------------------
    ls = wb.create_sheet("Lists")
    lists = {
        "A": ["Coverage"] + fw.STATES,
        "B": ["Depth"] + [d for d, _ in fw.DEPTH],
        "C": ["Logs to SIEM", "Yes", "Partial", "No"],
        "D": ["Signal type"] + fw.SIGNAL_TYPES,
        "E": ["Environment"] + fw.ENV_LABELS,
        "F": ["Asset class"] + [f"{n} {t}" for n, t, _q, _s in fw.BLOCKS] + ["Multiple"],
        "G": ["Status"] + fw.GAP_STATUS,
    }
    for col, vals in lists.items():
        for i, val in enumerate(vals, start=1):
            c = ls[f"{col}{i}"]
            c.value = val
            c.font = Font(name=F, size=10, bold=(i == 1), color="FFFFFF" if i == 1 else INK)
            if i == 1:
                c.fill = _fill(BAND)
        ls.column_dimensions[col].width = 32
    ls["I1"] = "Dropdown source lists. Edit here to change the options used on the other sheets."
    ls["I1"].font = Font(name=F, size=10, italic=True, color=INK3)

    def rng(col):
        return f"=Lists!${col}$2:${col}${len(lists[col])}"

    # ---------------------------- Coverage map ----------------------------
    ws = wb.create_sheet("Coverage Map", 0)
    ws.sheet_view.showGridLines = False
    ws["A1"] = fw.TITLE
    ws["A1"].font = Font(name=F, size=18, bold=True, color=BAND)
    ws["A2"] = f"{v['subtitle']}   |   {fw.TAGLINE}"
    ws["A2"].font = Font(name=F, size=10, color=INK3)
    ws.merge_cells("A1:D1")
    ws.merge_cells("A2:D2")

    L1 = get_column_letter(LAST - 1)
    for i, (lbl, val) in enumerate([("Prepared by", ""), ("Date", ""), ("Version", v["version"])], start=1):
        ws[f"{L1}{i}"] = lbl
        ws[f"{L1}{i}"].font = Font(name=F, size=9, bold=True, color=INK3)
        ws[f"{L1}{i}"].alignment = Alignment(horizontal="right")
        c = ws[f"{LASTL}{i}"]
        c.value = val or None
        c.font = Font(name=F, size=10, color="0000FF")
        c.fill = _fill(INPUTBG)
        c.border = box

    ws["A3"] = "How to use: " + fw.HOW_TO_USE + " " + fw.COVERAGE_MEANS
    ws["A3"].font = Font(name=F, size=9, color=INK2)
    ws["A3"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A3:E3")
    ws.row_dimensions[3].height = 30

    if v["scope"]:
        sc = ws.cell(4, 1, "SCOPE   " + v["scope"])
        sc.font = Font(name=F, size=9, bold=True, color="FFFFFF")
        for col in range(1, LAST + 1):
            ws.cell(4, col).fill = _fill(BAND2)
    else:
        sc = ws.cell(4, 1, "SCOPE   " + fw.BLANK_SCOPE)
        sc.font = Font(name=F, size=9, italic=True, color="0000FF")
        for col in range(1, LAST + 1):
            ws.cell(4, col).fill = _fill(INPUTBG)
    sc.alignment = Alignment(wrap_text=True, vertical="center")
    ws.merge_cells(f"A4:{LASTL}4")
    ws.row_dimensions[4].height = 30

    if v["banner"]:
        _banner(ws, 5, v["banner"], LAST)

    HDR = 6
    ws.cell(HDR, 1, "AI ASSET CLASS")
    ws.cell(HDR, 2, "ROW")
    for j, (name, sub) in enumerate(fw.ENVS):
        ws.cell(HDR, 3 + j, name.upper())
        ws.cell(HDR + 1, 3 + j, sub)
    ws.cell(HDR + 1, 1, "What you are looking for")
    for col in range(1, LAST + 1):
        for r in (HDR, HDR + 1):
            c = ws.cell(r, col)
            ext = col == LAST
            c.fill = _fill((ACCENT if r == HDR else ACCENT2) if ext else (BAND if r == HDR else BAND2))
            c.font = Font(name=F, size=10 if r == HDR else 8, bold=(r == HDR), color="FFFFFF")
            c.alignment = Alignment(wrap_text=True, vertical="center",
                                    horizontal="left" if col != 2 else "center")
            c.border = box
    ws.row_dimensions[HDR].height = 20
    ws.row_dimensions[HDR + 1].height = 38

    SUBS = ["What to look for", "Visibility tool(s)", "Coverage"]
    start = HDR + 2
    cov_rows, tool_rows = [], []
    for i, (num, title, question, sigs) in enumerate(fw.BLOCKS):
        r0 = start + i * 3
        ws.merge_cells(start_row=r0, start_column=1, end_row=r0 + 2, end_column=1)
        a = ws.cell(r0, 1, f"{num}  {title}\n{question}")
        a.font = Font(name=F, size=10, bold=True, color=BAND)
        a.alignment = Alignment(wrap_text=True, vertical="center")
        a.fill = _fill("FFF3D9" if num == "GOV" else "EDF3F8")
        for rr in range(r0, r0 + 3):
            ws.cell(rr, 1).border = box
            b = ws.cell(rr, 2, SUBS[rr - r0])
            b.font = Font(name=F, size=8, bold=(rr != r0), color=INK3 if rr == r0 else INK2)
            b.alignment = Alignment(wrap_text=True, vertical="center")
            b.fill = _fill("F5F8FB")
            b.border = box
        for j, sig in enumerate(sigs):
            col = 3 + j
            s = ws.cell(r0, col, sig)
            s.font = Font(name=F, size=8, color=INK2)
            s.alignment = Alignment(wrap_text=True, vertical="top")
            s.border = box
            t = ws.cell(r0 + 1, col)
            t.font = Font(name=F, size=10, color="0000FF")
            t.fill = _fill(INPUTBG)
            t.alignment = Alignment(wrap_text=True, vertical="center")
            t.border = box
            tool, cov0 = v["prefill"].get((num, j), (None, "Unknown"))
            t.value = tool
            c = ws.cell(r0 + 2, col, cov0)
            c.font = Font(name=F, size=9, bold=True, color=UNKTX)
            c.fill = _fill(UNKBG)
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = box
        ws.row_dimensions[r0].height = 70
        ws.row_dimensions[r0 + 1].height = 34
        ws.row_dimensions[r0 + 2].height = 18
        tool_rows.append(r0 + 1)
        cov_rows.append(r0 + 2)

    last = cov_rows[-1]
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 16
    for j in range(NENV):
        ws.column_dimensions[get_column_letter(3 + j)].width = 48

    dv = DataValidation(type="list", formula1=rng("A"), allow_blank=True, showDropDown=False)
    dv.error = "Choose Full, Partial, None or Unknown."
    dv.errorTitle = "Coverage"
    ws.add_data_validation(dv)
    for r in cov_rows:
        dv.add(f"C{r}:{LASTL}{r}")

    cf = f"C{start}:{LASTL}{last}"
    for txt, fill, fg in [("Full", FULLBG, FULLTX), ("Partial", PARTBG, PARTTX),
                          ("None", NONEBG, NONETX), ("Unknown", UNKBG, UNKTX)]:
        ws.conditional_formatting.add(cf, CellIsRule(
            operator="equal", formula=[f'"{txt}"'],
            fill=PatternFill(start_color=fill, end_color=fill, fill_type="solid"),
            font=Font(name=F, size=9, bold=True, color=fg)))

    leg = last + 2
    ws.cell(leg, 1, "COVERAGE KEY").font = Font(name=F, size=9, bold=True, color=INK3)
    colors = {"Full": (FULLBG, FULLTX), "Partial": (PARTBG, PARTTX), "None": (NONEBG, NONETX),
              "Unknown": (UNKBG, UNKTX)}
    for k, (state, meaning) in enumerate(fw.COVERAGE):
        bg, fg = colors[state]
        c = ws.cell(leg + k, 2, state)
        c.fill = _fill(bg)
        c.font = Font(name=F, size=9, bold=True, color=fg)
        c.alignment = Alignment(horizontal="center")
        c.border = box
        ws.cell(leg + k, 3, meaning).font = Font(name=F, size=9, color=INK2)
    for k, rule in enumerate([fw.TOOL_RULE, fw.CANDIDATE_RULE], start=4):
        ws.cell(leg + k, 2, rule).font = Font(name=F, size=8, italic=True, color=INK3)

    ws.freeze_panes = f"C{HDR + 2}"
    ws.print_area = f"A1:{LASTL}{leg + 5}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f"{HDR}:{HDR + 1}"

    # ---------------------------- Tool register ----------------------------
    tr = wb.create_sheet("Tool Register")
    tr.sheet_view.showGridLines = False
    tr["A1"] = "Visibility tool register"
    tr["A1"].font = Font(name=F, size=16, bold=True, color=BAND)
    tr["A2"] = ("One row per tool that gives you AI visibility today. Map rows covered = the rows it covers on the "
                "coverage map (for example 01, 02, 05 or GOV). Depth says whether it only sees the asset, sees the "
                "behaviour, or can stop it. " + fw.SIEM_RULE)
    tr["A2"].font = Font(name=F, size=9, color=INK2)
    tr["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    tr.merge_cells("A2:J2")
    tr.row_dimensions[2].height = 30
    if v["banner"]:
        _banner(tr, 3, v["banner"], 10)

    cols = [("Tool / product", 26), ("Vendor", 16), ("Type of signal", 28), ("Environment deployed", 22),
            ("Map rows covered", 22), ("Depth", 12), ("Logs to SIEM", 12),
            ("Known blind spot / gap", 44), ("Owner", 18), ("Notes", 24)]
    HR = 4
    for j, (h, w) in enumerate(cols, start=1):
        c = tr.cell(HR, j, h)
        c.fill = _fill(BAND)
        c.font = Font(name=F, size=9, bold=True, color="FFFFFF")
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = box
        tr.column_dimensions[get_column_letter(j)].width = w
    tr.row_dimensions[HR].height = 26

    FIRST = HR + 1
    LASTR = HR + max(25, len(v["register"]) + 10)
    for r in range(FIRST, LASTR + 1):
        for j in range(1, 11):
            c = tr.cell(r, j)
            c.font = Font(name=F, size=9, color="0000FF")
            c.alignment = Alignment(wrap_text=True, vertical="center")
            c.border = box
            if r % 2 == 0:
                c.fill = _fill("F7FAFD")
        tr.row_dimensions[r].height = 24
    for i, row in enumerate(v["register"]):
        for j, val in enumerate(row, start=1):
            if val:
                tr.cell(FIRST + i, j, val)
        tr.row_dimensions[FIRST + i].height = 48

    for key, col in [("D", "C"), ("E", "D"), ("B", "F"), ("C", "G")]:
        d = DataValidation(type="list", formula1=rng(key), allow_blank=True, showDropDown=False)
        tr.add_data_validation(d)
        d.add(f"{col}{FIRST}:{col}{LASTR}")
    tr.auto_filter.ref = f"A{HR}:J{LASTR}"
    tr.freeze_panes = f"A{FIRST}"
    tr.page_setup.orientation = "landscape"
    tr.page_setup.fitToWidth = 1
    tr.page_setup.fitToHeight = 0
    tr.sheet_properties.pageSetUpPr.fitToPage = True

    # ------------------------- Summary and actions -------------------------
    sm = wb.create_sheet("Summary & Actions")
    sm.sheet_view.showGridLines = False
    sm["A1"] = "Coverage summary and actions"
    sm["A1"].font = Font(name=F, size=16, bold=True, color=BAND)
    sm["A2"] = "All counts are live formulas over the coverage map. " + fw.SCORE_RULE
    sm["A2"].font = Font(name=F, size=9, color=INK3)
    if v["banner"]:
        _banner(sm, 3, v["banner"], 7)

    def head(row, labels):
        for j, h in enumerate(labels, start=1):
            c = sm.cell(row, j, h)
            c.fill = _fill(BAND)
            c.font = Font(name=F, size=9, bold=True, color="FFFFFF")
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center" if j > 1 else "left")
            c.border = box
        sm.row_dimensions[row].height = 24

    def score(r):
        s = sm.cell(r, 7, f"=IF(SUM(B{r}:D{r})=0,\"n/a\",(B{r}+C{r}*0.5)/SUM(B{r}:D{r}))")
        s.font = Font(name=F, size=9, bold=True)
        s.number_format = "0.0%"
        s.alignment = Alignment(horizontal="center")
        s.border = box
        return s

    def num_cell(r, j, formula):
        c = sm.cell(r, j, formula)
        c.font = Font(name=F, size=9)
        c.alignment = Alignment(horizontal="center")
        c.border = box
        return c

    sm["A5"] = "BY AI ASSET CLASS"
    sm["A5"].font = Font(name=F, size=10, bold=True, color=BAND)
    head(6, ["AI asset class", "Full", "Partial", "None", "Unknown", "Tools named", "Score"])
    for i, (num, title, _q, _s) in enumerate(fw.BLOCKS):
        r = 7 + i
        cr, tro = cov_rows[i], tool_rows[i]
        sm.cell(r, 1, f"{num}  {title}").font = Font(name=F, size=9, color=INK)
        sm.cell(r, 1).border = box
        for j, state in enumerate(fw.STATES, start=2):
            num_cell(r, j, f"=COUNTIF('Coverage Map'!$C${cr}:${LASTL}${cr},\"{state}\")")
        num_cell(r, 6, f"=COUNTA('Coverage Map'!$C${tro}:${LASTL}${tro})")
        score(r)

    tot = 7 + len(fw.BLOCKS)
    sm.cell(tot, 1, f"TOTAL ({len(fw.BLOCKS) * NENV} cells)").font = Font(name=F, size=9, bold=True, color=BAND)
    sm.cell(tot, 1).border = box
    for j in range(2, 7):
        c = num_cell(tot, j, f"=SUM({get_column_letter(j)}7:{get_column_letter(j)}{tot - 1})")
        c.font = Font(name=F, size=9, bold=True)
        c.fill = _fill("EDF3F8")
    score(tot).fill = _fill("EDF3F8")

    ENVBASE = tot + 3
    sm.cell(ENVBASE - 1, 1, "BY ENVIRONMENT").font = Font(name=F, size=10, bold=True, color=BAND)
    head(ENVBASE, ["Environment", "Full", "Partial", "None", "Unknown", "Tools named", "Score"])
    for j, (name, _sub) in enumerate(fw.ENVS):
        r = ENVBASE + 1 + j
        col = get_column_letter(3 + j)
        sm.cell(r, 1, name).font = Font(name=F, size=9, color=INK)
        sm.cell(r, 1).border = box
        for k, state in enumerate(fw.STATES, start=2):
            num_cell(r, k, f"=COUNTIF('Coverage Map'!${col}${start}:${col}${last},\"{state}\")")
        tool_cells = ",".join(f"'Coverage Map'!${col}${t}" for t in tool_rows)
        num_cell(r, 6, f"=COUNTA({tool_cells})")
        score(r)

    for a, b in [(7, tot), (ENVBASE + 1, ENVBASE + NENV)]:
        sm.conditional_formatting.add(f"G{a}:G{b}", CellIsRule(
            operator="lessThan", formula=["0.34"],
            fill=PatternFill(start_color=NONEBG, end_color=NONEBG, fill_type="solid"),
            font=Font(name=F, size=9, bold=True, color=NONETX)))
        sm.conditional_formatting.add(f"G{a}:G{b}", CellIsRule(
            operator="greaterThanOrEqual", formula=["0.67"],
            fill=PatternFill(start_color=FULLBG, end_color=FULLBG, fill_type="solid"),
            font=Font(name=F, size=9, bold=True, color=FULLTX)))

    labels = {n: f"{n} {t}" for n, t, _q, _s in fw.BLOCKS}
    GAP = ENVBASE + NENV + 3
    sm.cell(GAP - 1, 1, "BLIND SPOTS TO CLOSE").font = Font(name=F, size=10, bold=True, color=BAND)
    head(GAP, ["Gap / blind spot", "AI asset class", "Environment", "Proposed tool or approach", "Owner",
               "Target date", "Status"])
    gap_last = GAP + max(12, len(v["gaps"]) + 4)
    for r in range(GAP + 1, gap_last + 1):
        for j in range(1, 8):
            c = sm.cell(r, j)
            c.font = Font(name=F, size=9, color="0000FF")
            c.alignment = Alignment(wrap_text=True, vertical="center")
            c.border = box
        sm.row_dimensions[r].height = 22
    for i, g in enumerate(v["gaps"]):
        row = [g[0], labels.get(g[1], g[1])] + list(g[2:])
        for j, val in enumerate(row, start=1):
            if val:
                sm.cell(GAP + 1 + i, j, val)
        sm.row_dimensions[GAP + 1 + i].height = 48
    for key, col in [("F", "B"), ("E", "C"), ("G", "G")]:
        d = DataValidation(type="list", formula1=rng(key), allow_blank=True, showDropDown=False)
        sm.add_data_validation(d)
        d.add(f"{col}{GAP + 1}:{col}{gap_last}")

    DEC = gap_last + 3
    sm.cell(DEC - 1, 1, "DECISIONS REQUESTED").font = Font(name=F, size=10, bold=True, color=BAND)
    head(DEC, ["#", "Decision", "Owner", "By when"])
    decisions = v["decisions"] or [""] * 6
    for i, txt in enumerate(decisions, start=1):
        r = DEC + i
        sm.cell(r, 1, i).font = Font(name=F, size=9, bold=True)
        sm.cell(r, 1).alignment = Alignment(horizontal="center", vertical="center")
        d = sm.cell(r, 2, txt or None)
        d.font = Font(name=F, size=9, color=INK2 if txt else "0000FF")
        d.alignment = Alignment(wrap_text=True, vertical="center")
        for j in range(1, 5):
            sm.cell(r, j).border = box
            if j >= 3:
                sm.cell(r, j).font = Font(name=F, size=9, color="0000FF")
        sm.row_dimensions[r].height = 34 if txt else 20

    for col, w in [("A", 46), ("B", 40), ("C", 24), ("D", 34), ("E", 18), ("F", 14), ("G", 14)]:
        sm.column_dimensions[col].width = w
    sm.page_setup.orientation = "landscape"
    sm.page_setup.fitToWidth = 1
    sm.page_setup.fitToHeight = 0
    sm.sheet_properties.pageSetUpPr.fitToPage = True

    # ---------------------------- How to score ----------------------------
    hs = wb.create_sheet("How to Score")
    hs.sheet_view.showGridLines = False
    hs["A1"] = "How to score the map"
    hs["A1"].font = Font(name=F, size=16, bold=True, color=BAND)
    r = 2
    if v["banner"]:
        _banner(hs, r, v["banner"], 3)
        r += 1
    r += 1

    def section(title):
        nonlocal r
        c = hs.cell(r, 1, title)
        c.font = Font(name=F, size=11, bold=True, color=BAND)
        r += 1

    def para(text, col=1, merge_to=3, height=30):
        nonlocal r
        c = hs.cell(r, col, text)
        c.font = Font(name=F, size=10, color=INK2)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        hs.merge_cells(start_row=r, start_column=col, end_row=r, end_column=merge_to)
        hs.row_dimensions[r].height = height
        r += 1

    section("Coverage scale")
    for state, meaning in fw.COVERAGE:
        bg, fg = colors[state]
        c = hs.cell(r, 1, state)
        c.fill = _fill(bg)
        c.font = Font(name=F, size=10, bold=True, color=fg)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = box
        m = hs.cell(r, 2, meaning)
        m.font = Font(name=F, size=10, color=INK2)
        m.border = box
        hs.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        r += 1
    r += 1

    section("Rules")
    for rule in [fw.TOOL_RULE, fw.CANDIDATE_RULE, fw.COVERAGE_MEANS, fw.SIEM_RULE, fw.SCORE_RULE, fw.COLUMN_AXIS]:
        para(rule, height=32)
    r += 1

    section("Depth (tool register)")
    for depth, meaning in fw.DEPTH:
        c = hs.cell(r, 1, depth)
        c.font = Font(name=F, size=10, bold=True, color=BAND)
        c.border = box
        m = hs.cell(r, 2, meaning)
        m.font = Font(name=F, size=10, color=INK2)
        m.border = box
        hs.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        r += 1
    r += 1

    section("Steps")
    for n, (step, detail) in enumerate(fw.STEPS, start=1):
        c = hs.cell(r, 1, f"{n}. {step}")
        c.font = Font(name=F, size=10, bold=True, color=INK)
        c.alignment = Alignment(vertical="top")
        d = hs.cell(r, 2, detail)
        d.font = Font(name=F, size=10, color=INK2)
        d.alignment = Alignment(wrap_text=True, vertical="top")
        hs.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        hs.row_dimensions[r].height = 30
        r += 1
    r += 1
    hs.cell(r, 1, f"{fw.FOOTER}   |   framework v{fw.VERSION}").font = Font(name=F, size=9, italic=True,
                                                                             color=INK3)
    hs.column_dimensions["A"].width = 26
    hs.column_dimensions["B"].width = 60
    hs.column_dimensions["C"].width = 50

    # ------------------------------ Finish ------------------------------
    del wb["Sheet"]
    wb.move_sheet("Lists", offset=len(wb.sheetnames) - 1 - wb.sheetnames.index("Lists"))
    wb.active = 0
    p = wb.properties
    p.creator = "Blue Marshall"
    p.lastModifiedBy = "Blue Marshall"
    p.title = f"{fw.TITLE}: {v['label']}"
    p.subject = fw.TAGLINE
    p.keywords = "AI visibility, coverage map, shadow AI, MCP, agents"
    wb.save(path)
    return {"cov_rows": cov_rows, "tool_rows": tool_rows}
