#!/usr/bin/env bash
# Start OSII on the air-gapped machine (after "docker load -i osii-airgap-e38340f.tar").
#   ./run-osii.sh [extra docker run options]
# Models come from the "models" folder next to this script, or from MODELS_DIR.
# The library is kept in the Docker volume "osii-data".
# Examples:
#   ./run-osii.sh
#   MODELS_DIR=/srv/osii-models ./run-osii.sh -e OLLAMA_CHAT_MODEL=gpt-oss:20b -e OLLAMA_SYNTHESIS_MODEL=gpt-oss:20b
# Stop: docker stop osii      Start again: docker start osii      Log: docker logs -f osii
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
MODELS=$(cd "${MODELS_DIR:-$HERE/models}" && pwd)
# Ollama inside the container (UID 1001) writes small index files into the models
# folder; hand the folder to that user. Runs as root inside a throwaway container
# from the same image, so no sudo is needed.
docker run --rm --user 0 --network none -v "$MODELS":/models --entrypoint chown osii-airgap:e38340f -R 1001:1001 /models
docker run -d --name osii --restart unless-stopped \
  --network host --gpus all \
  -v osii-data:/data -v "$MODELS":/models \
  "$@" osii-airgap:e38340f
echo "Started. When \"docker logs -f osii\" shows \"[ready] OSII is running.\", open http://localhost:5173"
