# Ready-to-launch OSII image on Iron Bank's tesseract 5.5.4 base (UBI 9).
#
# Built on a connected machine by ./build.sh, which fills files/ from the
# checksummed air-gap bundle and the pinned OSII commit. The build warms the
# install once (Python environments and dashboard packages), so the image starts
# with no network. Ollama is inside the image; its models live in a volume at
# /models, and the OSII library lives in a volume at /data.
#
#   docker run -d --name osii --network host --gpus all \
#     -v osii-data:/data -v /srv/osii-models:/models osii-airgap:<tag>
#
# Then open http://localhost:5173 on the same machine.
FROM registry1.dso.mil/ironbank/opensource/tesseract-ocr/tesseract:5.5.4

USER 0
# make runs OSII's launcher; xz and zstd unpack Node and Ollama; procps gives ps/pkill.
RUN dnf -y install make xz zstd procps-ng && dnf clean all && rm -rf /var/cache/dnf
COPY files/tessdata/ /usr/local/share/tessdata/
RUN chmod 0644 /usr/local/share/tessdata/*.traineddata \
 && mkdir -p /opt/osii /data /models \
 && chown tess:tess /opt/osii /data /models

USER tess
WORKDIR /opt/osii
COPY --chown=tess:tess files/uv-x86_64-unknown-linux-gnu.tar.gz files/python.tar.gz files/node.tar.xz files/ollama-linux-amd64.tar.zst files/osii-source.tar.gz /tmp/osii-build/
RUN set -e; cd /tmp/osii-build \
 && mkdir -p /opt/osii/bin /opt/osii/ollama \
 && tar -xzf uv-x86_64-unknown-linux-gnu.tar.gz && install -m 0755 uv-x86_64-unknown-linux-gnu/uv uv-x86_64-unknown-linux-gnu/uvx /opt/osii/bin/ \
 && tar -xzf python.tar.gz -C /opt/osii \
 && tar -xJf node.tar.xz -C /opt/osii && mv /opt/osii/node-v* /opt/osii/node \
 && tar -I zstd -xf ollama-linux-amd64.tar.zst -C /opt/osii/ollama \
 && tar -xzf osii-source.tar.gz -C /opt/osii \
 && rm -rf /tmp/osii-build

COPY --chown=tess:tess osii.env /opt/osii/OSII/.env
COPY --chown=tess:tess --chmod=0755 osii-start osii-warmup /opt/osii/bin/

ENV PATH=/opt/osii/bin:/opt/osii/python/bin:/opt/osii/node/bin:/opt/osii/ollama/bin:/usr/local/bin:/usr/bin:/bin \
    UV_PYTHON_DOWNLOADS=never UV_CACHE_DIR=/opt/osii/uv-cache \
    npm_config_cache=/opt/osii/npm-cache npm_config_update_notifier=false npm_config_audit=false npm_config_fund=false \
    HAYSTACK_TELEMETRY_ENABLED=False DO_NOT_TRACK=1 HF_HUB_OFFLINE=1 FASTMCP_CHECK_FOR_UPDATES=off \
    OLLAMA_MODELS=/models OLLAMA_NO_CLOUD=1

# One full start with network: builds every Python environment and installs the
# dashboard packages, then stops. Later starts find them current and stay offline.
RUN /opt/osii/bin/osii-warmup

ENV UV_OFFLINE=1 npm_config_offline=true
VOLUME ["/data", "/models"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/opt/osii/bin/osii-start"]
