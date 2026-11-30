#!/usr/bin/env bash
# Start the Developer build workflow on GitHub Actions from main and say where to follow it. It ran on
# Depot from 2026-11-24 and is back on GitHub Actions from 2026-11-30 (.github/workflows/dev-build.yml).
set -euo pipefail

if ! command -v gh >/dev/null 2>&1; then
    echo "The GitHub CLI (gh) is not installed: https://cli.github.com" >&2
    exit 1
fi

echo "Starting the Developer build workflow on GitHub Actions from main..."
gh workflow run dev-build.yml --repo j0nsh1n/FlexWeek --ref main

echo "Started. It replaces the dev pre-release when it finishes."
echo "Follow it at https://github.com/j0nsh1n/FlexWeek/actions/workflows/dev-build.yml"
