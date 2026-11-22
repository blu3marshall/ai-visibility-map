# Contributing

Suggestions are welcome, especially:

- **Detection sources:** a tool, log source or query that gives visibility for a cell on the map.
- **Tool mappings:** which rows and environments a product really covers, and its known blind spots.
- **Wording:** a question or "what to look for" entry that is unclear or out of date.

Open an issue that names the cell (for example "03 / Cloud platforms") and says what you would change and why.
Please don't include anything about your own organisation's real coverage or gaps.

The framework lives in `src/framework.py`. If you send a pull request, change that file, run
`python3 build.py`, and commit the regenerated files with it.

Contributions to the framework (`src/framework.py`, its wording and the generated maps) are offered under
CC BY 4.0, and contributions to the code under MIT, the same licences as the rest of this repository. See the
Licence section of the README.
