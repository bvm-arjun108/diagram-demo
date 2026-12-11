#!/usr/bin/env bash
set -euo pipefail
base=${1:-main}; head=${2:-HEAD}; out=${3:-review-output}
mkdir -p "$out"
git show "$base:diagrams/architecture.drawio" > "$out/before.drawio"
git show "$head:diagrams/architecture.drawio" > "$out/after.drawio"
python3 scripts/compare.py "$out/before.drawio" "$out/after.drawio" > "$out/changes.md"
if [[ $(uname) == Darwin ]]; then
  renderer=("${DRAWIO_BIN:-/Applications/draw.io.app/Contents/MacOS/draw.io}")
else
  renderer=(xvfb-run -a "${DRAWIO_BIN:-drawio}")
fi
for v in before after; do
  "${renderer[@]}" --export --format svg --output "$out/$v.svg" "$out/$v.drawio"
  test -s "$out/$v.svg"
done
cat > "$out/index.html" <<'HTML'
<!doctype html><meta charset="utf-8"><title>Architecture review</title><style>body{font:16px system-ui;margin:24px;background:#f1f5f9;color:#172033}main{display:grid;grid-template-columns:1fr 1fr;gap:16px}section{background:white;padding:16px;border-radius:10px;overflow:auto}img{width:100%;min-width:500px}a{color:#2459a6}</style><h1>Architecture change review</h1><p><a href="changes.md">Open change summary</a> · <a href="before.svg">Full-size before</a> · <a href="after.svg">Full-size after</a></p><main><section><h2>Before</h2><img src="before.svg"></section><section><h2>After</h2><img src="after.svg"></section></main>
HTML
