#!/usr/bin/env bash
# Cut a folder into numbered pieces for GitHub release assets and DVDs, and write
# PIECES.txt (name, bytes, sha256) for reassemble.sh.
#   ./make-pieces.sh FOLDER OUT_DIR [PIECE_SIZE]
# PIECE_SIZE defaults to 2000M: under GitHub's 2 GiB asset limit, and two pieces
# fit on one 4.7 GB DVD. With UPLOAD_CMD set, each piece is handed to that command
# (as "$1") as soon as it is written, then deleted, so only one piece is on disk.
#   UPLOAD_CMD='gh release upload image-e38340f "$1" --repo owner/name' ./make-pieces.sh ...
set -euo pipefail
FOLDER=$(cd "$1" && pwd); OUT=$2; SIZE=${3:-2000M}
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
printf '# OSII transfer pieces for reassemble.sh: name<TAB>bytes<TAB>sha256\n' > "$OUT/PIECES.txt"
export OUT UPLOAD_CMD="${UPLOAD_CMD:-}"
tar -cf - -C "$(dirname "$FOLDER")" "$(basename "$FOLDER")" \
  | split -b "$SIZE" -d -a 3 --filter='bash -c '\''
      set -euo pipefail
      cat > "$FILE"
      printf "%s\t%s\t%s\n" "$(basename "$FILE")" "$(stat -c %s "$FILE")" "$(sha256sum "$FILE" | cut -c1-64)" >> "$OUT/PIECES.txt"
      if [ -n "$UPLOAD_CMD" ]; then bash -c "$UPLOAD_CMD" upload "$FILE" && rm -f "$FILE"; fi
      echo "piece $(basename "$FILE") done" >&2
    '\''' - "$OUT/osii-dist.part-"
echo "$(grep -vc '^#' "$OUT/PIECES.txt") pieces; manifest $OUT/PIECES.txt" >&2
