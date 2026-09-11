#!/usr/bin/env python
"""Git clean filter that strips outputs and execution state from notebooks.

Reads a .ipynb on stdin, writes the stripped notebook to stdout. Only the code
is kept, so git tracks the source of each cell and nothing that a run produced.
Working copies are untouched -- outputs stay visible locally.

Wire it up with tools/setup_git_filters.sh (or see README).
"""

import json
import sys

# Cell-level metadata written by Jupyter/VS Code while running a cell.
VOLATILE_CELL_METADATA = (
    "execution",
    "collapsed",
    "scrolled",
    "ExecuteTime",
)


def strip(notebook):
    for cell in notebook.get("cells", []):
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None

        metadata = cell.get("metadata", {})
        for key in VOLATILE_CELL_METADATA:
            metadata.pop(key, None)

    # Signal that no cell in the file has been executed.
    notebook.get("metadata", {}).pop("widgets", None)
    return notebook


def main():
    raw = sys.stdin.buffer.read()
    if not raw.strip():
        sys.stdout.buffer.write(raw)
        return

    try:
        notebook = json.loads(raw)
    except json.JSONDecodeError:
        # Not valid JSON (merge conflict markers, partial write) -- pass through
        # untouched rather than corrupting the file.
        sys.stdout.buffer.write(raw)
        return

    # indent=1 + ": " separators match nbformat's own writer, so stripped files
    # stay byte-comparable with what Jupyter saves.
    text = json.dumps(
        strip(notebook), indent=1, separators=(",", ": "), ensure_ascii=False, sort_keys=True
    )
    sys.stdout.buffer.write((text + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
