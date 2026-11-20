#!/usr/bin/env bash
# Start the local Nemotron Parse 2.0 server for OSII's Banyan extractor (no network access).
# GPU: the RTX 4070 (PCI order index 0); change NEMOTRON_GPU to move it.
# Bind address: the Docker bridge gateway, so only containers (and this host) can reach it.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=${NEMOTRON_GPU:-0}
export NEMOTRON_HOST=${NEMOTRON_HOST:-172.17.0.1} NEMOTRON_PORT=${NEMOTRON_PORT:-8110}
export NEMOTRON_MODEL_DIR=${NEMOTRON_MODEL_DIR:-$HERE/../ocr-eval/models/nemotron-parse-2.0}
exec "$HERE/../ocr-eval/nemotron-venv/bin/python" -I "$HERE/server.py"
