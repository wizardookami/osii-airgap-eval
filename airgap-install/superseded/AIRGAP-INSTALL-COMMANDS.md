# Installing OSII on the air-gapped RHEL 8 system (uv + Python 3.12)

These steps follow OSII's documented method: `.env` from `.env.example`, then `make dev`. The only additions point uv, npm and Tika at the transferred files and turn off every outbound path.

Run every command as the normal user who will run OSII, except the `sudo` lines. Use one terminal and run the steps in order.

## Before you start

The system needs:

- RHEL 8 x86_64. 8.10 was used in testing.
- An NVIDIA driver, version 550 or newer. Check with `nvidia-smi`.
- OS packages from your RHEL 8 BaseOS/AppStream media or local repository mirror. They are not part of the bundle:

```bash
sudo dnf install -y make tar xz zstd tesseract curl findutils procps-ng
```

`tesseract` (4.1.1, AppStream) is optional. It is used for OCR of scanned documents.

## 1. Verify the transferred bundle

If the bundle arrived as `osii-bundle.tar`, extract it first:

```bash
tar -xf osii-bundle.tar -C /media
```

Then check every file against the manifest:

```bash
export BUNDLE=/media/osii-bundle
cd $BUNDLE && sha256sum --quiet -c SHA256SUMS && echo checksums-ok
```

## 2. Create the install folder

```bash
sudo mkdir -p /opt/osii
sudo chown $USER: /opt/osii
```

## 3. Install uv

```bash
tar -xzf $BUNDLE/uv/uv-x86_64-unknown-linux-gnu.tar.gz -C /tmp
mkdir -p $HOME/.local/bin
install -m 0755 /tmp/uv-x86_64-unknown-linux-gnu/uv /tmp/uv-x86_64-unknown-linux-gnu/uvx $HOME/.local/bin/
```

## 4. Copy the package caches

uv and npm need write access to their caches, so copy them out of the read-only media:

```bash
cp -a $BUNDLE/uv-cache /opt/osii/uv-cache
cp -a $BUNDLE/npm-cache /opt/osii/npm-cache
```

## 5. Set the offline environment

Run this block in every terminal before steps 6 and 13. To make it permanent, append it to `~/.bashrc`.

```bash
export PATH=$HOME/.local/bin:/opt/osii/node-v22.23.5-linux-x64/bin:/opt/osii/ollama/bin:$PATH
export UV_OFFLINE=1 UV_CACHE_DIR=/opt/osii/uv-cache UV_PYTHON_DOWNLOADS=never
export npm_config_offline=true npm_config_cache=/opt/osii/npm-cache npm_config_update_notifier=false npm_config_audit=false npm_config_fund=false
export HAYSTACK_TELEMETRY_ENABLED=False DO_NOT_TRACK=1 HF_HUB_OFFLINE=1 FASTMCP_CHECK_FOR_UPDATES=off
export OLLAMA_HOST=127.0.0.1:11434 OLLAMA_MODELS=/opt/osii/ollama/models OLLAMA_NO_CLOUD=1
export OLLAMA_KEEP_ALIVE=-1 OLLAMA_MAX_LOADED_MODELS=2 OLLAMA_CONTEXT_LENGTH=32768
```

| Variable | Purpose |
|---|---|
| `UV_OFFLINE=1` | uv uses only its cache and never contacts PyPI |
| `UV_PYTHON_DOWNLOADS=never` | uv never tries to download a Python |
| `npm_config_offline=true` | npm installs only from the copied cache |
| `npm_config_update_notifier=false`, `npm_config_audit=false`, `npm_config_fund=false` | Turn off npm's update check, audit and funding requests |
| `HAYSTACK_TELEMETRY_ENABLED=False`, `DO_NOT_TRACK=1` | Turn off Haystack's telemetry, which OSII's RAG layer ships |
| `HF_HUB_OFFLINE=1` | Blocks Hugging Face model downloads |
| `FASTMCP_CHECK_FOR_UPDATES=off` | Stops OSII's MCP server from querying pypi.org at startup |
| `OLLAMA_NO_CLOUD=1` | Turns off Ollama's cloud models and web search |
| `OLLAMA_KEEP_ALIVE=-1` | Keeps both models loaded. OSII tests the embedder with an 8-second timeout, which a cold model load can exceed |
| `OLLAMA_CONTEXT_LENGTH=32768` | Context size for the Quadro RTX 8000 (48 GB). Use 8192 on a 24 GB card |

## 6. Install Python 3.12 with uv, from the transferred mirror

This is a one-time exception to `UV_PYTHON_DOWNLOADS=never`. The setting is overridden for this one command only, and the mirror is a local folder.

```bash
UV_PYTHON_DOWNLOADS=automatic UV_PYTHON_INSTALL_MIRROR=file://$BUNDLE/python-mirror uv python install 3.12.16
uv python find 3.12
```

## 7. Unpack Node.js and the OSII source

The OSII source tarball includes the processor-module `uv.lock` files generated on the connected machine.

```bash
tar -xJf $BUNDLE/node/node-v22.23.5-linux-x64.tar.xz -C /opt/osii
tar -xzf $BUNDLE/osii/OSII-3e8054b-with-module-locks.tar.gz -C /opt/osii
```

## 8. Install Ollama and the models

```bash
mkdir -p /opt/osii/ollama
tar -I zstd -xf $BUNDLE/ollama/ollama-linux-amd64.tar.zst -C /opt/osii/ollama
cp -a $BUNDLE/ollama/models /opt/osii/ollama/models
```

## 9. Pre-place the Tika jar

Without this, OSII downloads the jar on its first start.

```bash
mkdir -p /opt/osii/tika-cache
cp $BUNDLE/tika/tika-server-standard-3.3.3.jar /opt/osii/tika-cache/
```

## 10. Create OSII's `.env` (the documented step), with the offline model profile

```bash
cd /opt/osii/OSII
cp .env.example .env
sed -i -e 's#^OLLAMA_BASE_URL=.*#OLLAMA_BASE_URL=http://127.0.0.1:11434#' -e 's#^OLLAMA_CHAT_MODEL=.*#OLLAMA_CHAT_MODEL=granite4.1:30b#' -e 's#^OLLAMA_SYNTHESIS_MODEL=.*#OLLAMA_SYNTHESIS_MODEL=granite4.1:30b#' -e 's#^OLLAMA_EMBEDDING_MODEL=.*#OLLAMA_EMBEDDING_MODEL=nomic-embed-text:v1.5#' -e 's#^OSII_OLLAMA_ALLOWED_MODELS=.*#OSII_OLLAMA_ALLOWED_MODELS=#' -e 's#^OSII_INTAKE_PRESET=.*#OSII_INTAKE_PRESET=summary-search#' -e 's#^OSII_ENABLE_BANYAN=.*#OSII_ENABLE_BANYAN=false#' .env
echo "OSII_TIKA_CACHE_DIR=/opt/osii/tika-cache" >> .env
grep -E '^(OSII_SOURCE_DIR|OSII_PYTHON_VERSION|OLLAMA_|OSII_OLLAMA_ALLOWED_MODELS|OSII_INTAKE_PRESET|OSII_ENABLE_BANYAN|OSII_TIKA_CACHE_DIR)=' .env
```

What these settings do:

- **`OSII_OLLAMA_ALLOWED_MODELS=` (empty):** the Setup page can never request a model download.
- **`OSII_ENABLE_BANYAN=false`:** Banyan needs a separate NVIDIA Nemotron-Parse server, which is not part of this bundle.
- **Already correct in `.env.example`:** `OSII_PYTHON_VERSION=3.12` and `OSII_SOURCE_DIR=./osii-data/source`.

## 11. Add documents

```bash
mkdir -p /opt/osii/OSII/osii-data/source
```

Copy your documents into `/opt/osii/OSII/osii-data/source`. Alternatively, point `OSII_SOURCE_DIR` in `.env` at an existing folder.

## 12. Start the local LLM server and preload both models

```bash
mkdir -p /opt/osii/logs
nohup ollama serve >> /opt/osii/logs/ollama.log 2>&1 &
curl -fs http://127.0.0.1:11434/api/version
curl -fs -m 300 http://127.0.0.1:11434/api/embed -d '{"model":"nomic-embed-text:v1.5","input":"warmup","keep_alive":-1}' > /dev/null && echo embed-loaded
curl -fs -m 600 http://127.0.0.1:11434/api/generate -d '{"model":"granite4.1:30b","keep_alive":-1}' > /dev/null && echo chat-loaded
ollama ps
```

## 13. Start OSII (the documented command)

```bash
cd /opt/osii/OSII
make dev
```

The first start does the following:

1. Runs `uv sync` for the core and each processor module, from the cache.
2. Runs `npm ci` for the dashboard (592 packages) from the cache.
3. Starts every service.

Wait for `[ready] OSII is running.`, then open <http://localhost:5173>.

## Stopping and restarting

- **Stop OSII:** press Ctrl+C once in the `make dev` terminal.
- **Stop the LLM server:**

  ```bash
  pkill -f 'ollama serve'
  ```

- **Start again later:** open a new terminal and run the step 5 exports (unless you added them to `~/.bashrc`), then step 12's `nohup ollama serve` line and the two preload `curl` lines, then `cd /opt/osii/OSII && make dev`.

## Tested result

These exact commands were run on 2026-11-18. The download steps ran in a connected Rocky Linux 8.10 container. The install steps ran in a second Rocky Linux 8.10 container with **no network interface except loopback** (`curl https://pypi.org` failed: could not resolve host), with an RTX 3090 passed through.

What happened:

- All checksums passed.
- uv 0.13.7 installed Python 3.12.16 from the file mirror.
- `make dev` synced the core environment (106 packages) and the 4 enabled processor modules entirely from the uv cache, with no resolution errors.
- `npm ci` installed 592 dashboard packages offline.
- All services reported ready: API, worker, MCP, dashboard, 6 core processors, 7 module services, and Tika 3.3.3.
- Intake of the NIST CSF 2.0 PDF plus an image-only scanned PDF finished in 115 s. Both summaries were written by Granite (`ollama.synthesizer`). The scanned file had no text layer, so OSII fell back to Tika's OCR automatically.
- Grounded chat answered correctly with citations, in 10 to 12 s per question.
- No DNS or connection-failure messages appeared in the OSII or Ollama logs.

The test GPU had 24 GB, so it used `OLLAMA_CONTEXT_LENGTH=8192`. The Quadro RTX 8000 itself was not available for testing.

## Notes

- The OSII source is untouched apart from the generated processor-module `uv.lock` files. OSII's launcher, Makefile and lock files are used as shipped.
- Documents over about 300 KB of text (for example, an 85-page PDF) can exceed OSII's hard-coded 120-second summary timeout and get an extractive preview instead of an AI summary. Search and chat still work for those documents. The optional fix is the one-line change in `osii-synthesis-timeout.patch`, which applies to this same commit.
- To use the larger `granite4.1:30b-q8_0` model (about 32 GB) on the 48 GB card, it must be added to the download (`ollama pull granite4.1:30b-q8_0` in email step 6). Then set `OLLAMA_CHAT_MODEL` and `OLLAMA_SYNTHESIS_MODEL` to it in `.env` before the first start.
