#!/usr/bin/env bash
# Fresh OSII test container on this machine (not part of the air-gap documents).
# - Image osii:3e8054b (Iron Bank tesseract 5.5.4 base) built from the bundle.
# - OSII installed offline from ~/osii-bundle (mounted read-only), plan steps 3.4-3.7.
# - Test changes copied from ./changed-files (see osii-test-changes.patch):
#     binds 0.0.0.0 (dev_stack.py, tika runtime), Vite allowedHosts,
#     inventory API origin allow-list (OSII_ALLOWED_ORIGIN_HOSTS),
#     longer model and extraction timeouts (remote.py, bridge), OSII_OLLAMA_THINK (bridge),
#     a blank line between extractor segments in text.txt (remote.py),
#     Banyan: OpenCV imported only when used, configurable/streaming PDF rendering (BANYAN_PDF_DPI).
# - Banyan (Nemotron Parse) is enabled and points at ../nemotron-parse-server/server.py on the host
#   (start that first: ../nemotron-parse-server/run.sh).
# - Dashboard published on port 5173; Ollama is the existing "ollama" container.
# Usage: ./setup.sh CHAT_MODEL [THINK]     e.g. ./setup.sh gemma4:26b false
set -euo pipefail
MODEL=${1:-gemma4:26b}
THINK=${2:-false}
HERE=$(cd "$(dirname "$0")" && pwd)
NAME=osii-test
DATA=/home/andrewmauldin/projects/OSII/osii-container-data
BUNDLE_HOST=$HOME/osii-bundle
ALLOWED_HOSTS="192.168.2.58,$(hostname)"

docker image inspect osii:3e8054b >/dev/null 2>&1 || docker build --network none -t osii:3e8054b "$BUNDLE_HOST/premade/image-build"
mkdir -p "$DATA"
docker run --rm --user 0 -v "$DATA":/d osii:3e8054b chown 1001:1001 /d
docker run -d --name $NAME --gpus all -p 5173:5173 --add-host host.docker.internal:host-gateway \
  -v "$BUNDLE_HOST":/media/osii-bundle:ro -v "$DATA":/opt/osii osii:3e8054b sleep infinity

docker exec -i -e MODEL="$MODEL" -e THINK="$THINK" -e ALLOWED_HOSTS="$ALLOWED_HOSTS" $NAME bash -s <<'SCRIPT'
set -e
export BUNDLE=/media/osii-bundle
mkdir -p /opt/osii/bin /opt/osii/tika-cache /opt/osii/logs
tar -xzf $BUNDLE/uv/uv-x86_64-unknown-linux-gnu.tar.gz -C /tmp
install -m 0755 /tmp/uv-x86_64-unknown-linux-gnu/uv /tmp/uv-x86_64-unknown-linux-gnu/uvx /opt/osii/bin/
tar -xzf $BUNDLE/python/cpython-3.12.16+20261026-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz -C /opt/osii
tar -xJf $BUNDLE/node/node-v22.23.5-linux-x64.tar.xz -C /opt/osii
tar -xzf $BUNDLE/osii/OSII-3e8054b9f1e3ebeea9d29e6cc7a5f2205b4b05a5.tar.gz -C /opt/osii
mv /opt/osii/OSII-3e8054b9f1e3ebeea9d29e6cc7a5f2205b4b05a5 /opt/osii/OSII
cp -a $BUNDLE/npm-cache /opt/osii/npm-cache
cp $BUNDLE/tika/tika-server-standard-3.3.3.jar /opt/osii/tika-cache/
for M in llm-wiki-enrichers osii-tesseract tabular-dataset-processors tika-adapter banyan; do cp $BUNDLE/premade/module-locks/$M/uv.lock /opt/osii/OSII/osii-processor-modules/$M/uv.lock; done
cat > /opt/osii/osii-env.sh <<'EOF'
export PATH=/opt/osii/bin:/opt/osii/python/bin:/opt/osii/node-v22.23.5-linux-x64/bin:$PATH
export UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never UV_CACHE_DIR=/opt/osii/uv-cache
export npm_config_offline=true npm_config_cache=/opt/osii/npm-cache npm_config_update_notifier=false npm_config_audit=false npm_config_fund=false
export HAYSTACK_TELEMETRY_ENABLED=False DO_NOT_TRACK=1 HF_HUB_OFFLINE=1 FASTMCP_CHECK_FOR_UPDATES=off
EOF
. /opt/osii/osii-env.sh
cd /opt/osii/OSII
uv venv -q --python /opt/osii/python/bin/python3.12 osii-env
uv pip install -q --python osii-env/bin/python --no-index --find-links $BUNDLE/wheels -r $BUNDLE/premade/requirements/core.txt
uv pip install -q --python osii-env/bin/python --no-index --find-links $BUNDLE/wheels --no-deps -e osii-core -e osii-mcp -e osii-core/services/local-extractor -e osii-core/services/local-tesseract -e osii-core/services/local-synthesizer -e osii-core/services/local-embedder -e osii-core/services/local-enricher -e osii-core/services/model-provider-bridge
for M in llm-wiki-enrichers osii-tesseract tabular-dataset-processors tika-adapter banyan; do
  cd /opt/osii/OSII/osii-processor-modules/$M
  uv venv -q --python /opt/osii/python/bin/python3.12 osii-env
  uv pip install -q --python osii-env/bin/python --no-index --find-links $BUNDLE/wheels -r $BUNDLE/premade/requirements/$M.txt
  uv pip install -q --python osii-env/bin/python --no-index --find-links $BUNDLE/wheels --no-deps -e . -e ../../osii-core
done
cd /opt/osii/OSII && UV_PROJECT_ENVIRONMENT=$PWD/osii-env uv sync --frozen --dry-run --package osii --extra rag-haystack --package osii-mcp --package osii-local-extractor --package osii-local-tesseract --package osii-local-synthesizer --package osii-local-embedder --package osii-local-enricher --package osii-model-provider-bridge 2>&1 | tail -1
cp .env.example .env
sed -i -e 's#^OLLAMA_BASE_URL=.*#OLLAMA_BASE_URL=http://host.docker.internal:11434#' -e "s#^OLLAMA_CHAT_MODEL=.*#OLLAMA_CHAT_MODEL=$MODEL#" -e "s#^OLLAMA_SYNTHESIS_MODEL=.*#OLLAMA_SYNTHESIS_MODEL=$MODEL#" -e 's#^OLLAMA_EMBEDDING_MODEL=.*#OLLAMA_EMBEDDING_MODEL=nomic-embed-text:v1.5#' -e 's#^OSII_OLLAMA_ALLOWED_MODELS=.*#OSII_OLLAMA_ALLOWED_MODELS=#' -e 's#^OSII_INTAKE_PRESET=.*#OSII_INTAKE_PRESET=summary-search#' -e 's#^OSII_ENABLE_BANYAN=.*#OSII_ENABLE_BANYAN=true#' .env
cat >> .env <<EOF
OSII_TIKA_CACHE_DIR=/opt/osii/tika-cache
# Test settings (osii-test-container/setup.sh)
OSII_ALLOWED_ORIGIN_HOSTS=$ALLOWED_HOSTS
OSII_OLLAMA_THINK=$THINK
OSII_MODEL_CALL_TIMEOUT_SECONDS=900
OSII_SYNTHESIS_TIMEOUT_SECONDS=1800
OSII_EXTRACTION_TIMEOUT_SECONDS=7200
BANYAN_PDF_DPI=300
EOF
cat > osii-processor-modules/banyan/.env <<'EOF'
# Local Nemotron Parse 2.0 server on the host (nemotron-parse-server/server.py), reached through the Docker bridge.
NEMOPARSE_ENDPOINT="http://host.docker.internal:8110/v1"
NEMOPARSE_MODEL="nvidia/NVIDIA-Nemotron-Parse-2.0"
NEMOPARSE_API_KEY=""
EOF
mkdir -p /opt/osii/OSII/osii-data/source
echo INSTALL-DONE
SCRIPT

# Test changes
(cd "$HERE/changed-files" && find . -type f) | while read -r f; do
  docker cp "$HERE/changed-files/$f" "$NAME:/opt/osii/OSII/${f#./}"
  docker exec --user 0 $NAME chown tess:tess "/opt/osii/OSII/${f#./}"
done

docker exec -d $NAME bash -c '. /opt/osii/osii-env.sh && cd /opt/osii/OSII && exec setsid make dev > /opt/osii/logs/make-dev.log 2>&1 < /dev/null'
echo "Started. Dashboard: http://192.168.2.58:5173  Log: docker exec $NAME tail -f /opt/osii/logs/make-dev.log"
