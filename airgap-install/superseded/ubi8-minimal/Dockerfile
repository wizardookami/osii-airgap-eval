# OSII base image on Iron Bank UBI 8 minimal, built with no network.
#
# Build context: a folder holding this Dockerfile and an rpms/ subfolder with
#   - the 6 tool RPMs:  tar gzip xz zstd findutils make
#   - optional, for OCR: the 29 UBI library/font RPMs plus tesseract and
#     leptonica from RHEL 8 AppStream
# See WHEELHOUSE-TEST-STEPS.txt, step A3, for the download commands.
#
#   docker build --network none -t osii-ironbank:test <context folder>
#
# Every RPM's signature is checked against the keys in the image (Red Hat's).
# For a test with non-Red Hat stand-in RPMs, put that vendor's public key in
# rpms/ as RPM-GPG-KEY-<name>; it is imported before the check.
#
# Tested 2026-11-18 on registry1.dso.mil/ironbank/redhat/ubi/ubi8-minimal:8.10.
FROM registry1.dso.mil/ironbank/redhat/ubi/ubi8-minimal:8.10

USER 0
COPY rpms/ /tmp/rpms/
RUN for k in /tmp/rpms/RPM-GPG-KEY-*; do if [ -e "$k" ]; then rpm --import "$k"; fi; done \
 && rpm -K /tmp/rpms/*.rpm \
 && rpm -Uvh /tmp/rpms/*.rpm \
 && rm -rf /tmp/rpms \
 && mkdir -p /opt/osii /home/osii \
 && chown -R 1001:0 /opt/osii /home/osii \
 && chmod -R g=u /opt/osii /home/osii

ENV HOME=/home/osii
USER 1001
WORKDIR /home/osii
