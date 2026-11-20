# OSII image on Iron Bank UBI 8 minimal, without Tesseract, built with no network.
# Use it when scanned documents are OCR'd by Nemotron Parse (plan step 3.12) or
# not at all. OSII's Tesseract routes and Tika's OCR will not work in it.
#
# Build context: this folder with an rpms/ subfolder holding the tool RPMs
# (tar gzip xz zstd findutils make and their dependencies; plan step 1.3-U).
#
#   docker build --network none -t osii:3e8054b /path/to/image-build-ubi8
#
# Every RPM's Red Hat signature is checked before install.
# The base image was tested 2026-11-18 (OSII install and services, no GPU work).
FROM registry1.dso.mil/ironbank/redhat/ubi/ubi8-minimal:8.10

USER 0
COPY rpms/ /tmp/rpms/
RUN rpm -K /tmp/rpms/*.rpm \
 && rpm -Uvh /tmp/rpms/*.rpm \
 && rm -rf /tmp/rpms \
 && mkdir -p /opt/osii /home/osii \
 && chown -R 1001:0 /opt/osii /home/osii \
 && chmod -R g=u /opt/osii /home/osii

ENV HOME=/home/osii
USER 1001
WORKDIR /home/osii
