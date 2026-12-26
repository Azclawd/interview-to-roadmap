#!/usr/bin/env bash
# Rebuild dist/interview-to-roadmap.skill, the file people upload to the Claude app.
# Run it after changing SKILL.md, references, scripts, assets or examples.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p dist "$work/interview-to-roadmap"
cp -R SKILL.md LICENSE references scripts assets examples "$work/interview-to-roadmap/"
find "$work" -name __pycache__ -prune -exec rm -rf {} +
rm -f dist/interview-to-roadmap.skill
(cd "$work" && zip -qrX - interview-to-roadmap) > dist/interview-to-roadmap.skill
echo "Built dist/interview-to-roadmap.skill"
