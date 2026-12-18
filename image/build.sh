#!/usr/bin/env bash
# Build the ready-to-launch OSII image on a connected machine.
#   ./build.sh [OSII_COMMIT]
# Inputs: the air-gap bundle's checksummed archives (uv, Python, Node, Ollama),
# the Iron Bank tesseract image (loaded from the bundle if not present), and the
# OSII source at the pinned commit with osii-image-changes.patch applied.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
BUNDLE=${BUNDLE:-$HOME/osii-bundle}
OSII_REPO=${OSII_REPO:-https://github.com/sandialabs/OSII.git}
COMMIT=${1:-e38340f54621381b6087db292b3adf3440243bd5}
TAG=osii-airgap:${COMMIT:0:7}
BASE=registry1.dso.mil/ironbank/opensource/tesseract-ocr/tesseract:5.5.4
F=$HERE/files

echo "== Checking the bundle archives"
(cd "$BUNDLE/uv" && sha256sum -c --quiet uv-x86_64-unknown-linux-gnu.tar.gz.sha256)
(cd "$BUNDLE/python" && sha256sum -c --quiet SHA256SUMS.python)
(cd "$BUNDLE/node" && sha256sum -c --quiet SHASUMS256.node)
(cd "$BUNDLE/ollama" && sha256sum -c --quiet sha256sum.ollama)
cp "$BUNDLE/uv/uv-x86_64-unknown-linux-gnu.tar.gz" "$F/"
cp "$BUNDLE/python/cpython-3.12.16+20261026-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz" "$F/python.tar.gz"
cp "$BUNDLE/node/node-v22.23.5-linux-x64.tar.xz" "$F/node.tar.xz"
cp "$BUNDLE/ollama/ollama-linux-amd64.tar.zst" "$F/"
mkdir -p "$F/tessdata"
cp "$BUNDLE"/premade/image-build/tessdata/*.traineddata "$F/tessdata/"

echo "== OSII source at $COMMIT, with osii-image-changes.patch"
SRC=$(mktemp -d)
trap 'rm -rf "$SRC"' EXIT
git clone -q "$OSII_REPO" "$SRC/OSII"
git -C "$SRC/OSII" checkout -q "$COMMIT"
git -C "$SRC/OSII" apply "$HERE/osii-image-changes.patch"
rm -rf "$SRC/OSII/.git"
tar -czf "$F/osii-source.tar.gz" -C "$SRC" OSII

echo "== Base image"
docker image inspect "$BASE" > /dev/null 2>&1 || docker load -i "$BUNDLE/images/tesseract-5.5.4.tar"

echo "== Building $TAG"
docker build -t "$TAG" "$HERE"
docker image ls "$TAG"
