#!/usr/bin/env bash
# Builds Arede Display from sources/ into fonts/ with the Google Fonts toolchain:
# variable font (fonts/variable), static OTF and TTF, and WOFF2.
# Requires: pip install -r requirements.txt
set -euo pipefail
cd "$(dirname "$0")/.."

# Reproducible builds: stamp the fonts with the date of the last commit that changed
# sources/ (falling back to the last commit, e.g. in a shallow clone) instead of the
# current time, so rebuilding unchanged sources gives byte-identical binaries.
if [ -z "${SOURCE_DATE_EPOCH:-}" ] && git rev-parse --git-dir >/dev/null 2>&1; then
  SOURCE_DATE_EPOCH="$(git log -1 --format=%ct -- sources/)"
  [ -n "$SOURCE_DATE_EPOCH" ] || SOURCE_DATE_EPOCH="$(git log -1 --format=%ct)"
fi
[ -n "${SOURCE_DATE_EPOCH:-}" ] && export SOURCE_DATE_EPOCH

rm -rf fonts sources/instance_ufos
gftools builder sources/config.yaml
rm -rf sources/instance_ufos sources/build.ninja sources/.ninja_log
echo "== done"
ls -la fonts/*
