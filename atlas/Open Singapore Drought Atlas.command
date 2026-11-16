#!/bin/zsh
set -eu
cd "$(dirname "$0")/.."
if [[ ! -x .venv/bin/python ]]; then
  print 'Create the Python 3.12 environment and install requirements.txt first. See atlas/README.md.'
  exit 1
fi
if [[ ! -f data/atlas/site/assets/metadata.json ]]; then
  .venv/bin/python scripts/prepare_atlas.py
fi
print 'Open http://127.0.0.1:8789/ in your browser. Leave this window open to keep the map running.'
exec .venv/bin/python scripts/serve_atlas.py --port 8789
