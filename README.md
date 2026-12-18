# OSII air-gapped install and resource evaluation

This repository has the plan for installing [sandialabs/OSII](https://github.com/sandialabs/OSII) (commit `3e8054b`) on an air-gapped system. It also has the tests run to choose which models and OCR tools to carry there.

To run OSII from a prebuilt image instead of installing it, see [`image/`](image/) and [`image/dist/README.md`](image/dist/README.md). The built image and its models are attached to the [`image-e38340f` release](https://github.com/wizardookami/osii-airgap-eval/releases/tag/image-e38340f) as 2000 MB pieces for DVD transfer; [`image/release/REASSEMBLE.txt`](image/release/REASSEMBLE.txt) explains how to download, burn and rebuild them.

Start with these two:

- **Install plan:** [`airgap-install/OSII-AIRGAP-PLAN.txt`](airgap-install/OSII-AIRGAP-PLAN.txt) covers the download, transfer, install and restart steps, using the premade wheelhouse method.
- **Test report:** [`report/OSII-air-gap-resource-selection.md`](report/OSII-air-gap-resource-selection.md) covers the candidate models and OCR tools, their sizes and test results, the settings needed, and requests for the OSII developers.

## Contents

| Folder or file | What it holds |
| --- | --- |
| [`airgap-install/OSII-AIRGAP-PLAN.txt`](airgap-install/OSII-AIRGAP-PLAN.txt) | Step-by-step plan. Choose the base image, the models to pull and whether to include Nemotron Parse. |
| [`airgap-install/premade/`](airgap-install/premade/) | Files the plan uses. Checksums are in `premade/SHA256SUMS`. |
| `airgap-install/premade/requirements/` | Hash-pinned Python package lists: OSII core, 5 processor modules, build tools, and Nemotron |
| `airgap-install/premade/module-locks/<module>/uv.lock` | Lock files the processor modules need offline |
| `airgap-install/premade/npm-packages.txt` | The 567 dashboard packages |
| `airgap-install/premade/image-build/` | Dockerfile for the Iron Bank tesseract 5.5.4 base |
| `airgap-install/premade/image-build-ubi8/` | Dockerfile for the Iron Bank UBI 8 minimal base, without Tesseract |
| `airgap-install/premade/nemotron/` | Nemotron Parse server and the script that starts it inside the OSII container |
| `airgap-install/premade/osii-files/` | Changed OSII files for the Nemotron option and for turning thinking off (plan step 3.4) |
| `airgap-install/premade/osii-lan-proxy.mjs` | Optional proxy so other machines can open the dashboard (plan step 3.11) |
| [`airgap-install/superseded/`](airgap-install/superseded/) | Earlier plans kept for reference: the uv-cache email method, wheelhouse notes and test steps, the RHEL 8 native install, and an older UBI 8 Dockerfile that needed AppStream. Replaced by the plan above. |
| [`image/`](image/) | Build files for the ready-to-launch Iron Bank image of OSII `main` (commit `e38340f`), and the README and launch script that ship with it. The built image and models aren't stored here. |
| [`report/`](report/) | The test report (Markdown export) |
| [`test-container/`](test-container/) | The test container: `setup.sh`, the changed OSII files and `osii-test-changes.patch`. It includes the LAN-access changes, which are for testing only and are not part of the install plan. |
| [`nemotron-parse-server/`](nemotron-parse-server/) | The Nemotron server as run on the test host, with its README |
| [`ocr-eval/`](ocr-eval/) | OCR comparison: 12 test pages, hand-checked reference text, every method's output, scoring scripts, `RESULTS.md`, and the three follow-up tests in `gap-tests/` |
| [`model-compare/`](model-compare/) | Model comparison scripts, AFI text, OCR text excerpts, OSII summaries, results and `results-textbooks/GRADES.md` |
| [`test-docs/`](test-docs/) | Download links for every test document (`SOURCES.md`, `afi/`). The PDFs aren't stored here. |

## Not included

These are large downloads, so they aren't stored here. The plan or the scripts show how to get each one.

- **Nemotron Parse 2.0 model** (3.4 GB) and its Python environment (6.8 GB): plan step 1.11.
- **Ollama models** (0.3–19 GB each): plan step 1.10.
- **Tesseract best English model** (`tessdata_best/eng.traineddata`, 15 MB), used only in the OCR comparison: https://github.com/tesseract-ocr/tessdata_best
- **The test PDFs:** see `test-docs/SOURCES.md`.

## Notes

- The scripts in `ocr-eval/` and `model-compare/` were run on the test workstation. Some have its paths or LAN address written in, such as `test-container/setup.sh` and `ocr-eval/gap-tests/chattest/`. Adjust them before reuse.
- `nemotron-parse-server/run.sh` expects `../ocr-eval/models/nemotron-parse-2.0` and `../ocr-eval/nemotron-venv`, which aren't stored here.
- The premade files match OSII commit `3e8054b9f1e3ebeea9d29e6cc7a5f2205b4b05a5`. A newer OSII commit needs them, and the changed OSII files, regenerated.
