#!/usr/bin/env bash
# Scaffold a Doodle Story HyperFrames project.
#   bash setup_project.sh "<episode folder>/hf-<slug>-9x16"
set -euo pipefail
SK="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$1"; NAME="$(basename "$DEST")"
npx --yes hyperframes@latest init "$DEST" --non-interactive --example=blank --skill=general-video >/dev/null
cd "$DEST"
mkdir -p assets/img assets/fonts assets/fonts-src assets/vendor assets/vo compositions tools transcripts
cp "$SK/template/assets/wb.js" "$SK/template/assets/wb.css" assets/
cp "$SK/template/tools/"*.py tools/
cp "$SK/template/compositions/"*.example.html compositions/
curl -sL -o assets/vendor/gsap.min.js https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js
# handwriting font (LXGW WenKai TC, OFL) — subset later with tools/build-fonts.py
[ -f assets/fonts-src/LXGWWenKaiTC-Medium.ttf ] || curl -sL -o assets/fonts-src/LXGWWenKaiTC-Medium.ttf \
  https://github.com/lxgw/LxgwWenkaiTC/releases/download/v1.522/LXGWWenKaiTC-Medium.ttf
# hand + the series' shared art
cp "$SK/assets/hand-marker.png" assets/img/
python3 - "$NAME" <<'PY'
import json, sys
m = json.load(open("meta.json")); m["id"] = m["name"] = sys.argv[1]; json.dump(m, open("meta.json", "w"), indent=2)
PY
echo "ready: $DEST"
