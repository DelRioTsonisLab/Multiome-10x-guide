#!/usr/bin/env bash
set -euo pipefail

root="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
out="$root/_site"

rm -rf "$out"
cp -R "$root/site" "$out"
if [ -d "$root/pipeline" ]; then
  cp -R "$root/pipeline" "$out/pipeline"
fi
