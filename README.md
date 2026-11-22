# AI Visibility Map

What AI is running in your environment, and which tool can actually see it?

The AI Visibility Map is a free coverage map for security teams. It crosses five classes of AI asset with
four environments, plus one governance band. For every cell you name the tool that gives you visibility and
score it. The empty and None cells are your blind spots, and they become the action list.

It comes in three formats that hold the same map: Excel, Markdown and a printable HTML page. There is a blank
template and a fully worked example for a fictional company.

By Blue Marshall, written up at
[bluemarshall.dev](https://bluemarshall.dev/posts/ai-visibility-which-tool-can-see-your-ai/).
**Two licences:** the framework, the template and the worked example are
[CC BY 4.0](LICENSE-CC-BY-4.0.txt); the build code is [MIT](LICENSE). See [Licence](#licence) for which
file is which and how to give credit.

## The grid

| AI asset class | The question it answers |
|---|---|
| 01 Models and model endpoints | Which models run or are called, by whom, and with what data? |
| 02 Agents and copilots | What acts on its own, under whose identity, with what permissions? |
| 03 MCP servers and tool connectors | What can an AI reach into, and who approved that connection? |
| 04 AI pipelines and data flows | Where does your data go to be embedded, trained on, or retrieved? |
| 05 AI tooling, runtimes and supply chain | What AI code and dependencies are installed, and can you trust them? |
| GOV Governance and assurance | For whatever runs here: is it approved, is it audited, and can you enforce policy? |

The four environments are the columns:

- **On-premises:** workstations and servers, including OT or industrial segments.
- **Cloud platforms:** Azure, AWS, Google Cloud.
- **SaaS - Internal (in-tenant):** AI inside apps you license, for example Microsoft 365 Copilot.
- **SaaS - External / Shadow (egress):** third-party AI reached over the network.

Sanctioned versus shadow AI is the column axis, so it is not repeated as rows. Every cell lists what to look
for in that environment.

## Scoring

| Coverage | Meaning |
|---|---|
| Full | Discovered, monitored, and the logs land in the SIEM |
| Partial | Some assets or some signal only |
| None | Confirmed blind spot |
| Unknown | Not assessed yet, or the tool is unverified |

- Every cell scored Full, Partial or None must name the tool that provides it. A score with no tool is not
  coverage.
- Start the tool name with `?` when the tool is deployed and could cover the cell but nobody has confirmed it.
  Leave those cells Unknown until someone checks.
- A tool that only blocks, with no inventory or logging, is Partial.
- If a tool's logs do not reach the SIEM, its coverage is Partial.
- Score = (Full + half of Partial) / cells assessed. Unknown cells are left out, so a map full of Unknowns is
  not a good score, it is an unfinished map.

## What's in the repo

| Path | What it is |
|---|---|
| `template/` | The blank map in all three formats. Start here. |
| `examples/northbridge/` | A worked example for Northbridge Corp, a fictional mid-size company. |
| `src/framework.py` | The framework itself: rows, columns, what to look for, scoring rules. The single source of truth. |
| `src/example_northbridge.py` | The data behind the worked example. |
| `src/build_*.py`, `src/map_template.html` | The generators for each format. |
| `build.py` | Rebuilds everything. |

The Northbridge example is invented for teaching. Every tool, score, gap and decision in it is made up.

## How to use each format

- **Excel (`ai-visibility-map.xlsx`):** coverage dropdowns with colours, a tool register, live summary
  counts and scores by row and by environment, blind spots, decisions, and a How to Score sheet. Dropdown
  options live on the Lists sheet.
- **Markdown (`ai-visibility-map.md`):** fillable tables that render on GitHub. Good for keeping the map in a
  repo next to your detection content, with history in git.
- **HTML (`ai-visibility-map.html`):** a two-page printable map. Open it in a browser, type into the cells,
  and print or save as PDF. Entries are kept in your browser only (localStorage). Use Export JSON and Import
  JSON to move them. Nothing is sent anywhere and the page makes no network requests.

## Steps

1. **Set the scope.** Which AI services are approved, the size of the estate, cloud footprint, tenants, and
   any OT or industrial segments.
2. **List your tools** in the register: endpoint, network, identity, cloud posture, SaaS audit, SIEM.
3. **Map tools to cells.** Name the tool that answers each cell's question.
4. **Score each cell.** A score needs a named tool.
5. **List the blind spots.** Every None and every empty cell becomes a gap with an owner and a date.
6. **Ask for decisions** that only leadership can make.
7. **Re-score** on a set date.

## Rebuild

Edit `src/framework.py` (the framework) or `src/example_northbridge.py` (the example), then:

```bash
pip install -r requirements.txt
python3 build.py
```

This regenerates `template/` and `examples/northbridge/`. Don't edit the generated files by hand;
the next build overwrites them.

## Licence

This repository has two licences. Which one applies depends on the file:

| Licence | Covers |
|---|---|
| **CC BY 4.0** ([LICENSE-CC-BY-4.0.txt](LICENSE-CC-BY-4.0.txt)) | The framework: `src/framework.py` (the grid, the questions, what to look for and the scoring rules), everything under `template/` and `examples/northbridge/`, and the map's written content in this README (the grid and scoring sections) |
| **MIT** ([LICENSE](LICENSE)) | The code: `build.py`, `src/build_xlsx.py`, `src/build_md.py`, `src/build_html.py`, `src/map_template.html` and `src/example_northbridge.py` |

`src/example_northbridge.py` is code and stays MIT, so the generators work without licence friction. The
Northbridge example it produces is framework content: the files under `examples/northbridge/` are CC BY 4.0.

The AI Visibility Map framework by Blue Marshall is licensed under the Creative Commons Attribution 4.0
International License (CC BY 4.0). To view a copy of this license, visit
<https://creativecommons.org/licenses/by/4.0/>. The full legal code is in
[LICENSE-CC-BY-4.0.txt](LICENSE-CC-BY-4.0.txt) and at <https://creativecommons.org/licenses/by/4.0/legalcode>.

In the words of the licence summary on creativecommons.org, you are free to:

- **Share:** copy and redistribute the material in any medium or format for any purpose, even commercially.
- **Adapt:** remix, transform, and build upon the material for any purpose, even commercially.

Under the following terms:

- **Attribution:** You must give appropriate credit, provide a link to the license, and indicate if changes
  were made. You may do so in any reasonable manner, but not in any way that suggests the licensor endorses
  you or your use.
- **No additional restrictions:** You may not apply legal terms or technological measures that legally
  restrict others from doing anything the license permits.

To give credit, name Blue Marshall, link to [bluemarshall.dev](https://bluemarshall.dev), link to the licence
and say what you changed. For example: "Based on the AI Visibility Map by Blue Marshall
(https://bluemarshall.dev), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: added a sixth
row for robotics." The generated workbooks, Markdown and HTML carry "Blue Marshall, bluemarshall.dev" but not
the licence line, so add the full credit when you share one.

The method behind the map is written up at
[bluemarshall.dev](https://bluemarshall.dev/posts/ai-visibility-which-tool-can-see-your-ai/).
