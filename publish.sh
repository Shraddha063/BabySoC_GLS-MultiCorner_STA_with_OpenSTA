#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/Shraddha063/BabySoC_GLS-MultiCorner_STA_with_OpenSTA.git"

if [ -n "$(git status --porcelain 2>/dev/null || true)" ]; then
  echo "This folder already has Git changes. Stop and inspect before publishing."
  exit 1
fi

if [ ! -f README.md ] || [ ! -f results/corner_summary.csv ]; then
  echo "Run this script from the extracted BabySoC_clean_assignment_submission folder."
  exit 1
fi

if [ ! -d .git ]; then
  git init
fi

git checkout -B main
git add README.md results constraints scripts graphs

echo "Files to be published:"
git diff --cached --name-only

git -c user.name="Shraddha Desai" -c user.email="$(git config user.email || printf 'YOUR_GITHUB_EMAIL')" commit -m "Add original BabySoC GLS and multi-corner STA analysis"
git remote remove origin 2>/dev/null || true
git remote add origin "$REPO_URL"
git push -u origin main
