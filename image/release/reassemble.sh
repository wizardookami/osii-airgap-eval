#!/usr/bin/env bash
# Rebuild the OSII transfer folder (osii-image-dist) from its numbered pieces.
# Needs only bash, tar and coreutils; no network and no other programs.
#
#   ./reassemble.sh --disc /run/media/$USER/DVD [--to /srv]   pieces on DVDs, one disc at a time
#   ./reassemble.sh --from /path/to/pieces      [--to /srv]   all pieces in one folder
#   ./reassemble.sh --check /path/to/pieces                   only verify pieces in a folder
#
# --to is where osii-image-dist/ is created (default: the current folder). It needs
# about 35 GB free, plus room for one piece (2 GB) while discs are read.
# Every piece is checked against PIECES.txt before it is used, and the finished
# folder is checked against its own SHA256SUMS. Then follow osii-image-dist/README.md.
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
# Run from a copy on local disk, so the DVD this script came from can be ejected.
if [ -z "${OSII_REASSEMBLE_COPY:-}" ]; then
  copy=$(mktemp -d "${TMPDIR:-/tmp}/osii-reassemble.XXXXXX")
  cp "$0" "$copy/reassemble.sh"
  [ -f "$HERE/PIECES.txt" ] && cp "$HERE/PIECES.txt" "$copy/"
  OSII_REASSEMBLE_COPY=$copy exec bash "$copy/reassemble.sh" "$@"
fi
MANIFEST=$HERE/PIECES.txt
MODE= SRC= DEST=$PWD
usage() { sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
while [ $# -gt 0 ]; do
  case $1 in
    --disc|--from|--check) MODE=${1#--}; SRC=${2:-}; shift 2 || usage ;;
    --to) DEST=${2:-}; shift 2 || usage ;;
    -h|--help) usage ;;
    *) echo "Unknown option: $1" >&2; usage ;;
  esac
done
[ -n "$MODE" ] && [ -n "$SRC" ] || usage
[ -f "$MANIFEST" ] || { echo "PIECES.txt not found next to this script ($HERE)." >&2; exit 2; }

names=() sizes=() sums=()
while IFS=$'\t' read -r name size sum; do
  case $name in ''|\#*) continue ;; esac
  names+=("$name"); sizes+=("$size"); sums+=("$sum")
done < "$MANIFEST"
count=${#names[@]}
total=0; for s in "${sizes[@]}"; do total=$((total + s)); done
echo "PIECES.txt lists $count pieces, $((total / 1000000000)) GB in all." >&2

check_piece() {  # path index -> 0 if size and sha256 match
  local f=$1 i=$2 actual
  [ "$(stat -c %s "$f")" = "${sizes[$i]}" ] || { echo "  WRONG SIZE: $f" >&2; return 1; }
  actual=$(sha256sum "$f" | cut -d' ' -f1)
  [ "$actual" = "${sums[$i]}" ] || { echo "  CHECKSUM MISMATCH: $f" >&2; return 1; }
}

if [ "$MODE" = check ]; then
  bad=0
  for i in "${!names[@]}"; do
    f=$SRC/${names[$i]}
    if [ ! -f "$f" ]; then echo "  missing: ${names[$i]}" >&2; bad=1; continue; fi
    printf '  %s ' "${names[$i]}" >&2
    if check_piece "$f" "$i"; then echo OK >&2; else bad=1; fi
  done
  [ $bad = 0 ] && echo "All $count pieces are present and correct." >&2 || echo "Some pieces are missing or damaged." >&2
  rm -rf "$OSII_REASSEMBLE_COPY"
  exit $bad
fi

mkdir -p "$DEST"; DEST=$(cd "$DEST" && pwd)
case $SRC in /*) ;; *) SRC=$PWD/$SRC ;; esac
cd "$DEST"  # keep the working folder off the disc
if [ ! -w "$DEST" ]; then echo "$DEST is not writable (is it the DVD?). Use --to with a folder on disk." >&2; exit 2; fi
if [ -e "$DEST/osii-image-dist" ]; then echo "$DEST/osii-image-dist already exists; remove it or choose another --to." >&2; exit 2; fi
scratch=0; [ "$MODE" = disc ] && scratch=$(( ${sizes[0]} + 100000000 ))
need=$(( (total + scratch) / 1024 ))
free=$(df -Pk "$DEST" | awk 'NR==2 {print $4}')
if [ "$free" -lt "$need" ]; then echo "Not enough space in $DEST: need $((need / 1000)) MB, have $((free / 1000)) MB." >&2; exit 2; fi
WORK=$DEST/.osii-reassemble.$$
mkdir -p "$WORK"
trap 'rm -rf "$WORK" "$OSII_REASSEMBLE_COPY"' EXIT

# Prompts go to the terminal; without one (scripted use) answers come from stdin.
ask() {
  if { : < /dev/tty; } 2>/dev/null; then printf '%s' "$1" > /dev/tty; read -r REPLY < /dev/tty
  else printf '%s\n' "$1" >&2; read -r REPLY || REPLY=q; fi
}

# Writes the pieces, in order and checked, to stdout for tar.
emit() {
  local i f src=$SRC
  for i in "${!names[@]}"; do
    f=$src/${names[$i]}
    if [ "$MODE" = disc ]; then
      while [ ! -f "$f" ]; do
        ask "Insert the disc with ${names[$i]} ($((i + 1)) of $count). Press Enter when it is mounted at $src, type another mount point, or q to stop: "
        case $REPLY in q|Q) echo "Stopped." >&2; return 1 ;; '') ;; *) src=$REPLY ;; esac
        f=$src/${names[$i]}
      done
      echo "  copying ${names[$i]} from disc..." >&2
      cp "$f" "$WORK/piece"; f=$WORK/piece
    elif [ ! -f "$f" ]; then
      echo "Missing piece ${names[$i]} in $src." >&2; return 1
    fi
    echo "  checking ${names[$i]} ($((i + 1)) of $count)" >&2
    check_piece "$f" "$i" || { echo "Stopped at ${names[$i]}: replace this piece (re-copy or re-burn it) and run again." >&2; return 1; }
    cat "$f"
    if [ "$MODE" = disc ]; then rm -f "$WORK/piece"; fi
  done
  return 0
}

echo "Rebuilding into $DEST/osii-image-dist" >&2
if ! emit | tar -xf - -C "$WORK"; then
  echo "Reassembly did not finish; nothing was kept." >&2; exit 1
fi
mv "$WORK/osii-image-dist" "$DEST/osii-image-dist"
echo "Checking the finished files against osii-image-dist/SHA256SUMS..." >&2
(cd "$DEST/osii-image-dist" && sha256sum --quiet -c SHA256SUMS)
echo "Done: $DEST/osii-image-dist is complete and verified. Next: follow its README.md (docker load, then ./run-osii.sh)." >&2
