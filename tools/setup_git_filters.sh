#!/usr/bin/env bash
# Register the notebook-output-stripping filter for this clone.
# Git filter config lives in .git/config, which is not tracked, so every clone
# runs this once. Without it, .gitattributes references a filter git doesn't
# know and notebooks get committed with their outputs.
set -euo pipefail

cd "$(dirname "$0")/.."

PYTHON=python
if [ -x ".venv/Scripts/python.exe" ]; then
  PYTHON=".venv/Scripts/python.exe"
elif [ -x ".venv/bin/python" ]; then
  PYTHON=".venv/bin/python"
fi

git config filter.nbstrip.clean "$PYTHON tools/strip_notebook_output.py"
git config filter.nbstrip.smudge cat
git config filter.nbstrip.required true

echo "Registered filter.nbstrip using $PYTHON"
echo "Run 'git add --renormalize .' to restage already-tracked notebooks."
