#!/usr/bin/env bash
# One command per change: bump version, build, test, sign, install if a phone is on adb.
set -euo pipefail
cd "$(dirname "$0")"
old=$(cat VERSION); trap 'echo $old > VERSION' ERR
echo $((old+1)) > VERSION
python3 build.py >/dev/null
python3 smoke.py
python3 apk.py >/dev/null
apksigtool verify Emberpack.apk 2>/dev/null
cp Emberpack.html dist/index.html
trap - ERR
if command -v adb >/dev/null && adb get-state >/dev/null 2>&1; then
  adb install -r Emberpack.apk && adb shell am start -n org.emberpack.game/.Main
fi
cp ../CLAUDE.md CLAUDE.md
git add -A && git commit -qm "v$(cat VERSION)${1:+: $1}" && git tag -f "v$(cat VERSION)" >/dev/null
if git remote get-url origin >/dev/null 2>&1; then git push -q origin main 2>/dev/null; echo "pushed: the installed app will update on next open"; else echo "NOT PUSHED: no GitHub remote"; fi
echo "released v$(cat VERSION)"
