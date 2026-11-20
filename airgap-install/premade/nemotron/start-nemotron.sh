#!/bin/sh
# Start the Nemotron Parse server inside the OSII container (needs --gpus all).
# OSII's Banyan module reaches it at http://127.0.0.1:8110/v1. Log: /opt/osii/logs/nemotron.log
. /opt/osii/osii-env.sh
export HF_HOME=/opt/osii/nemotron/hf-home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export NEMOTRON_MODEL_DIR=/opt/osii/nemotron/nemotron-parse-2.0
export NEMOTRON_HOST=127.0.0.1 NEMOTRON_PORT=8110 NEMOTRON_DEVICE=cuda:0
exec /opt/osii/nemotron/env/bin/python -I /opt/osii/nemotron/server.py
