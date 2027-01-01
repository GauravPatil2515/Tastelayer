#!/usr/bin/env bash
# Sparse checkout of the selected families from google/fonts, pinned to a revision.
set -euo pipefail
REV="${1:-d50d12f162efc7bde4ce60f64b03949c56c9f317}"
cd "$(dirname "$0")/.."
DEST=data/fonts
if [ ! -d "$DEST/.git" ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/google/fonts.git "$DEST"
fi
git -C "$DEST" fetch -q --depth 1 origin "$REV"
dirs=()
for slug in $(python -c 'from tastelayer.fonts import FAMILIES; print(" ".join(FAMILIES))'); do
  for lic in ofl apache ufl; do
    if git -C "$DEST" cat-file -e "$REV:$lic/$slug" 2>/dev/null; then dirs+=("$lic/$slug"); break; fi
  done
done
git -C "$DEST" sparse-checkout set "${dirs[@]}"
git -C "$DEST" checkout -q "$REV"
echo "checked out ${#dirs[@]} families at $REV"
