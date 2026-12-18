# Ready-to-launch OSII image: build files

These files build `osii-airgap:<commit>`, a Docker image on Iron Bank's tesseract 5.5.4 base with OSII fully installed. It runs on the air-gapped machine with no network. How to install and run the built image is in [`dist/README.md`](dist/README.md); that README and `run-osii.sh` go in the transfer folder.

| File | Purpose |
| --- | --- |
| `build.sh` | Builds the image on a connected machine. It defaults to OSII commit `e38340f`. |
| `Dockerfile` | The image: OS packages, toolchain, OSII, Ollama, then a one-time warm start |
| `osii-image-changes.patch` | Changes applied to OSII: long-document timeouts, thinking off for Gemma in summaries and chat, a blank line between OCR text blocks, and the Grounded text paging fix |
| `osii.env` | OSII settings baked into the image; each can be overridden with `docker run -e` |
| `osii-warmup` | Build-time start that installs every Python environment and dashboard package, then stops |
| `osii-start` | Container entry point: starts Ollama and OSII, and stops both cleanly |
| `export-models.sh` | Copies chosen Ollama models from an existing Ollama folder or volume into the models folder that ships with the image |
| `dist/` | The README and launch script for the transfer folder |
| `release/` | `make-pieces.sh` cuts the transfer folder into 2000 MB pieces for a GitHub release and DVDs. `reassemble.sh` and `REASSEMBLE.txt` rebuild it on the air-gapped machine, one disc at a time, with bash, tar and coreutils only. |

## Build

`build.sh` takes its inputs from the air-gap bundle (`BUNDLE`, default `~/osii-bundle`), so no new download is needed:

- the Iron Bank tesseract image tar
- the checksummed uv, Python, Node.js and Ollama archives
- the Tesseract language data

It clones OSII at the pinned commit and applies the patch.

```bash
./build.sh
```

```bash
./export-models.sh comfyui_ollama ../osii-image-dist/models gemma4:26b gpt-oss:20b nomic-embed-text:v1.5
```

```bash
docker save -o ../osii-image-dist/osii-airgap-e38340f.tar osii-airgap:e38340f
```

Then copy `dist/README.md` and `dist/run-osii.sh` into the transfer folder, and write its `SHA256SUMS`.

To publish it as pieces (see the `image-e38340f` release):

```bash
UPLOAD_CMD='gh release upload image-e38340f "$1" --repo wizardookami/osii-airgap-eval' release/make-pieces.sh ../osii-image-dist ../pieces 2000M
```

Then upload `PIECES.txt`, `release/reassemble.sh` and `release/REASSEMBLE.txt` to the same release.

## Notes

- **uv's cache stays in the image.** Each start re-checks OSII's own packages and needs the build tools stored there. Without them, an offline start fails.
- **The launcher's output is unbuffered** (`PYTHONUNBUFFERED=1`). Otherwise its `[ready]` line stays in the buffer when the output goes to a file or a Docker log.
- **Banyan is turned off** (`OSII_ENABLE_BANYAN=false`), because this image doesn't include Nemotron.
