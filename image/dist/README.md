# OSII ready-to-launch image for the air-gapped system

One Docker image with everything installed, plus a folder of models. Nothing is downloaded or built on the air-gapped machine.

| File | What it is | Size |
| --- | --- | --- |
| `osii-airgap-e38340f.tar` | The image `osii-airgap:e38340f` (`docker save`) | 3.9 GB |
| `models/` | Ollama models: `gemma4:26b`, `gpt-oss:20b`, `nomic-embed-text:v1.5` | 31 GB |
| `run-osii.sh` | Starts the container with the right options | |
| `SHA256SUMS` | Checksums of every file here | |

## What's in the image

- **Base:** Iron Bank `tesseract-ocr/tesseract:5.5.4` (UBI 9), runs as the non-root user `tess` (UID 1001).
- **OSII:** `sandialabs/OSII` `main` at commit `e38340f` (2026-12-15). It includes four changes, in `osii-image-changes.patch` in the build folder:
  - longer timeouts for long documents
  - thinking off for Gemma in summaries and chat
  - a blank line between OCR text blocks
  - the Grounded text paging fix
- **Runtimes:** Python 3.12.16, uv 0.13.7, Node.js 22.23.5. Every Python environment and the dashboard packages were installed at build time.
- **Ollama 0.40.16:** runs inside the container. Models are read from the `/models` volume.
- **OCR:** Tesseract 5.5.4 with English and orientation data. PDFs with a text layer use native text; scans fall back to Tesseract page OCR. Nemotron Parse is not included.
- **Defaults:**
  - chat and summaries use `gemma4:26b` with thinking off
  - embeddings use `nomic-embed-text:v1.5`
  - `gpt-oss:20b` can be chosen in Setup

## Air-gapped machine needs

- Docker, the NVIDIA driver and the NVIDIA Container Toolkit. The CUDA Toolkit (`nvcc`) isn't needed.
- About 40 GB of disk for the image and models, plus room for the library.

Check the GPU path once:

```bash
nvidia-smi
```

```bash
docker info | grep -i runtimes
```

## Install

If you received this folder as numbered pieces (`osii-dist.part-*` from the GitHub release or on DVDs), rebuild it first with `reassemble.sh`, following `REASSEMBLE.txt`. The script checks every piece and every file.

Otherwise, copy this folder to the machine. Then:

```bash
sha256sum -c SHA256SUMS
```

```bash
docker load -i osii-airgap-e38340f.tar
```

```bash
./run-osii.sh
```

Follow the start-up with `docker logs -f osii`. The first start loads Gemma onto the GPU, which takes a minute or two. When the log shows `[ready] OSII is running.`, open http://localhost:5173 in a browser on the same machine.

OSII listens only on 127.0.0.1, with host networking, so it can be opened only from this machine.

## Using it

- **Add documents:** use the dashboard's Intake page to upload, or copy files into the container's source folder:

  ```bash
  docker cp mydocs/. osii:/data/source/
  ```

- **Library and settings:** stored in the Docker volume `osii-data` (`/data` in the container), with logs in `/data/logs`. They survive restarts and image updates.
- **Stop and start:** `docker stop osii` stops OSII and Ollama cleanly. `docker start osii` brings them back. The container restarts on boot unless it was stopped.
- **Switch the default model:**

  ```bash
  docker rm -f osii
  ```

  ```bash
  ./run-osii.sh -e OLLAMA_CHAT_MODEL=gpt-oss:20b -e OLLAMA_SYNTHESIS_MODEL=gpt-oss:20b
  ```

  Removing the container keeps the library. Models saved in Setup take precedence over these defaults.

## Launch settings

Pass these to `run-osii.sh` as `-e NAME=value`.

| Setting | Default | Use |
| --- | --- | --- |
| `OLLAMA_CHAT_MODEL`, `OLLAMA_SYNTHESIS_MODEL` | `gemma4:26b` | Default chat and summary model |
| `OSII_OLLAMA_THINK` | `false` | `true` turns thinking on: better reasoning, about 6 times slower |
| `OLLAMA_CONTEXT_LENGTH` | `32768` | Suits a 48 GB GPU; use `8192` on a 24 GB card |
| `OSII_OLLAMA_PORT` | `11434` | Change it if something else on the machine uses 11434 |
| `OSII_TESSERACT_PORT` | `8080` | Change it if something else uses 8080 |
| `OSII_PRELOAD_MODELS` | chat and embedding model | Models loaded onto the GPU at start |
| `OSII_EXTERNAL_OLLAMA` | not set | URL of an Ollama outside the container; the internal one is then not started |
| `OSII_EXTRACTION_TIMEOUT_SECONDS` | `7200` | Longest OCR of one document |

OSII also uses ports 5173, 8092–8095, 8097–8100, 8510 and 8511 on 127.0.0.1.

## Tested (2026-12-18, RTX 3090 workstation)

- **Offline start:** with no network at all (`--network none`), the container started Ollama and listed the three models. OSII checked its packages, all clean with nothing downloaded, and every service reported ready.
- **OCR:** two image-only PDFs went through native text, then fell back to Tesseract page OCR. That took 2 s and 6 s, and embeddings were saved.
- **AI summary:** an AI summary of one page with `gemma4:26b`, thinking off, took 16 s. Gemma ran fully on the GPU at about 89 tokens/s.
- **Chat:** a chat question returned an answer, not an empty one.
- **Restart:** `docker stop` finished in 6 s; after `docker start` OSII was ready again and the library was kept.
- **Browser:** with host networking, the dashboard opened at http://localhost:5173.
- **Not tested:** the Quadro RTX 8000, and running with `--gpus` but no internet on a separate machine. The offline test used `--network none` on this workstation.
