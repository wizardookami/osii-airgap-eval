#!/usr/bin/env bash
# Copy chosen Ollama models (manifests + the blobs they reference) into a folder
# that becomes the image's /models volume. Works from an existing Ollama models
# folder or Docker volume, so nothing is downloaded again.
#   ./export-models.sh SOURCE DEST model:tag [model:tag ...]
# SOURCE: an Ollama models folder (contains manifests/ and blobs/) or a Docker
#         volume name whose models are under /models (as in the ollama/ollama image).
# Example: ./export-models.sh comfyui_ollama ../osii-image-dist/models gemma4:26b gpt-oss:20b nomic-embed-text:v1.5
set -euo pipefail
SRC=$1; DEST=$2; shift 2
mkdir -p "$DEST"
DEST=$(cd "$DEST" && pwd)
if [ -d "$SRC" ]; then SRC_MOUNT="$(cd "$SRC" && pwd):/src/models:ro"; else SRC_MOUNT="$SRC:/src:ro"; fi
# A throwaway root container reads the (often root-owned) source and writes the copy
# owned by UID 1001, the image's user.
docker run --rm -v "$SRC_MOUNT" -v "$DEST:/dst" --user 0 --entrypoint sh \
  registry1.dso.mil/ironbank/opensource/tesseract-ocr/tesseract:5.5.4 -c '
set -e
mkdir -p /dst/manifests/registry.ollama.ai/library /dst/blobs
for ref in "$@"; do
  name=${ref%%:*}; tag=${ref#*:}; [ "$tag" = "$ref" ] && tag=latest
  m=/src/models/manifests/registry.ollama.ai/library/$name/$tag
  [ -f "$m" ] || { echo "missing model $ref" >&2; exit 1; }
  mkdir -p /dst/manifests/registry.ollama.ai/library/$name
  cp "$m" /dst/manifests/registry.ollama.ai/library/$name/$tag
  for d in $(grep -o "sha256:[0-9a-f]*" "$m" | sort -u); do
    b=/dst/blobs/sha256-${d#sha256:}
    [ -f "$b" ] || cp /src/models/blobs/sha256-${d#sha256:} "$b"
  done
  echo "copied $ref"
done
chown -R 1001:1001 /dst
' sh "$@"
# Checksums of every blob are their own names; verify them.
(cd "$DEST/blobs" && for b in sha256-*; do echo "${b#sha256-}  $b"; done | sha256sum -c --quiet) && echo "blob checksums OK"
du -sh "$DEST"
