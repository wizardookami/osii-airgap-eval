# OSII air-gapped install: wheelhouse method (alternative)

This is an alternative to the uv-cache method in `EMAIL-download-request.txt` and
`AIRGAP-INSTALL-COMMANDS.md`. Those files are unchanged, so you can switch back.

The difference is in how the Python packages are carried:

| | uv-cache method (current) | Wheelhouse method (this file) |
|---|---|---|
| What is carried | uv's internal cache, 1.5 GB | Plain `.whl` files and pinned requirements files, 470 MB, 155 files |
| uv version on the air-gapped side | Must match the uv that filled the cache (0.13.7) | Any recent uv. Tested with uv 0.11.25 |
| Python install | `uv python install` from the mirror (needs uv 0.13.7) | Unpack the Python tarball directly; no uv involved |
| Environments built by | `make dev` on first start | You, with `uv pip install`. Then `make dev` checks them and finds them up to date |

Everything else (Node, npm cache, Tika, Ollama and models, OSII source with module
lock files) is the same as the current method.

## Connected side (RHEL 8): replaces email steps 7 and 10

Run email steps 0–6, 8 and 9 as written. Then, instead of step 7:

```bash
export PATH=$HOME/.local/bin:$PATH
mkdir -p $BUNDLE/wheels $BUNDLE/reqs $HOME/osii-work/python
tar -xzf $BUNDLE/python-mirror/20261026/cpython-3.12.16+20261026-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz -C $HOME/osii-work/python
export PY=$HOME/osii-work/python/python/bin/python3.12
cd $HOME/osii-work
tar -xzf $BUNDLE/osii/OSII-3e8054b-with-module-locks.tar.gz
```

Export pinned requirements (with sha256 hashes) from OSII's lock files. Add
`--extra postgres` to the first command only if you will use the PostgreSQL
storage backend.

```bash
cd $HOME/osii-work/OSII
uv export --frozen --no-dev --no-emit-workspace --package osii --extra rag-haystack --package osii-mcp --package osii-local-extractor --package osii-local-tesseract --package osii-local-synthesizer --package osii-local-embedder --package osii-local-enricher --package osii-model-provider-bridge -o $BUNDLE/reqs/core.txt
cd $HOME/osii-work/OSII/osii-processor-modules/llm-wiki-enrichers && uv export --frozen --no-dev --no-emit-local -o $BUNDLE/reqs/llm-wiki-enrichers.txt
cd $HOME/osii-work/OSII/osii-processor-modules/osii-tesseract && uv export --frozen --no-dev --no-emit-local -o $BUNDLE/reqs/osii-tesseract.txt
cd $HOME/osii-work/OSII/osii-processor-modules/tabular-dataset-processors && uv export --frozen --no-dev --no-emit-local -o $BUNDLE/reqs/tabular-dataset-processors.txt
cd $HOME/osii-work/OSII/osii-processor-modules/tika-adapter && uv export --frozen --no-dev --no-emit-local -o $BUNDLE/reqs/tika-adapter.txt
cd $HOME/osii-work/OSII/osii-processor-modules/banyan && uv export --frozen --no-dev --no-emit-local --extra osii -o $BUNDLE/reqs/banyan.txt
```

Download the wheels with pip. pip checks every file against the hashes in the
requirements files.

```bash
cd $BUNDLE
$PY -m pip download --no-cache-dir --only-binary=:all: --no-deps -d wheels -r reqs/core.txt
$PY -m pip download --no-cache-dir --only-binary=:all: --no-deps -d wheels -r reqs/llm-wiki-enrichers.txt
$PY -m pip download --no-cache-dir --only-binary=:all: --no-deps -d wheels -r reqs/osii-tesseract.txt
$PY -m pip download --no-cache-dir --only-binary=:all: --no-deps -d wheels -r reqs/tabular-dataset-processors.txt
$PY -m pip download --no-cache-dir --only-binary=:all: --no-deps -d wheels -r reqs/tika-adapter.txt
$PY -m pip download --no-cache-dir --only-binary=:all: --no-deps -d wheels -r reqs/banyan.txt
```

Download the build tools that OSII's own packages need for editable installs.
`editables` is required by hatchling and is easy to miss.

```bash
$PY -m pip download --no-cache-dir --only-binary=:all: -d wheels hatchling==1.33.0 setuptools==84.2.1 editables==0.6
ls wheels | wc -l
```

The count should be about 155. Then run email step 10 (the checksum manifest).
The `uv-cache` folder is not needed with this method. Leave out step 7's `uv sync`
commands and `$BUNDLE/uv-cache`.

## Air-gapped side: replaces install steps 3, 4 (uv-cache part), 5 (`UV_*` lines) and 6

Install any uv you have (the bundled 0.13.7 is fine) into `$HOME/.local/bin`.

Unpack Python directly. No uv is involved, so the uv version doesn't matter:

```bash
mkdir -p /opt/osii
tar -xzf $BUNDLE/python-mirror/20261026/cpython-3.12.16+20261026-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz -C /opt/osii
/opt/osii/python/bin/python3.12 --version
```

In the step 5 export block, use these lines in place of the `PATH` and `UV_` lines.
`/opt/osii/python/bin` must be on `PATH` so that `make dev`'s `--python 3.12`
finds this Python.

```bash
export PATH=$HOME/.local/bin:/opt/osii/python/bin:/opt/osii/node-v22.23.5-linux-x64/bin:/opt/osii/ollama/bin:$PATH
export UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never UV_CACHE_DIR=/opt/osii/uv-cache
```

Run install step 7 (unpack Node and the OSII source). Then build the core environment:

```bash
cd /opt/osii/OSII
uv venv --python /opt/osii/python/bin/python3.12 osii-env
uv pip install --python osii-env/bin/python --no-index --find-links $BUNDLE/wheels -r $BUNDLE/reqs/core.txt
uv pip install --python osii-env/bin/python --no-index --find-links $BUNDLE/wheels --no-deps -e osii-core -e osii-mcp -e osii-core/services/local-extractor -e osii-core/services/local-tesseract -e osii-core/services/local-synthesizer -e osii-core/services/local-embedder -e osii-core/services/local-enricher -e osii-core/services/model-provider-bridge
```

Build one environment for each processor module. Repeat these three commands with
`M` set to `llm-wiki-enrichers`, `osii-tesseract`, `tabular-dataset-processors`,
`tika-adapter` and `banyan`:

```bash
M=llm-wiki-enrichers
cd /opt/osii/OSII/osii-processor-modules/$M && uv venv --python /opt/osii/python/bin/python3.12 osii-env
uv pip install --python osii-env/bin/python --no-index --find-links $BUNDLE/wheels -r $BUNDLE/reqs/$M.txt
uv pip install --python osii-env/bin/python --no-index --find-links $BUNDLE/wheels --no-deps -e . -e ../../osii-core
```

Optional check before starting. It should report no changes:

```bash
cd /opt/osii/OSII && UV_PROJECT_ENVIRONMENT=$PWD/osii-env uv sync --frozen --dry-run --package osii --extra rag-haystack --package osii-mcp --package osii-local-extractor --package osii-local-tesseract --package osii-local-synthesizer --package osii-local-embedder --package osii-local-enricher --package osii-model-provider-bridge
```

Then continue with install steps 8–13 as written (Ollama, Tika, `.env`, documents,
`ollama serve`, `make dev`).

## Tested (2026-11-18)

Download: blank `rockylinux:8.10` container with network. Install: Rocky 8.10
container with `--network none`, using **uv 0.11.25** (not the 0.13.7 that
created the lock files):

- All 6 environments built offline from the wheelhouse.
- `make dev` started with a new, empty `UV_CACHE_DIR`. Each `uv sync` only checked
  the environments ("Resolved … packages") and installed nothing. The cache was
  48 KB afterward.
- npm installed 592 packages from the npm cache. The core API (8511), all 12
  processor services, the MCP server, Tika and the dashboard all came up healthy.
- Not covered in this run: Ollama and the models (unchanged from the current
  method, which was tested end to end), the GPU and Banyan.

## Things to know

- **OSII updates.** If OSII's `uv.lock` or a module's `uv.lock` changes, re-export
  the requirements and download the wheels again. `make dev` installs nothing
  in this setup, so an environment that no longer matches its lock fails
  offline rather than being updated.
- **PostgreSQL.** `uv sync` keeps the environment exactly matching the lock for
  the current storage backend. With the default sidecar backend it removes the
  PostgreSQL packages on every start. Export with `--extra postgres` and install
  it only if you set `OSII_STORAGE_BACKEND=postgres`.
- **Using pip instead of uv for installs** should also work with the same
  files (`python3.12 -m venv`, then
  `python -m pip install --no-index --find-links …`), but it was not tested here.
