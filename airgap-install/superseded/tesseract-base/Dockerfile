# OSII base image on Iron Bank tesseract 5.5.4 (UBI 9), built with no network.
#
# Build context: a folder holding this Dockerfile plus
#   rpms/      make, xz, zstd (UBI 9 versions, downloaded from this same image)
#   tessdata/  eng.traineddata and osd.traineddata (tesseract-ocr/tessdata_fast 4.1.0)
#
#   docker build --network none -t osii-tesseract-base:test <context folder>
#
# The image already has tar, gzip, findutils, curl and tesseract. It has no
# language data of its own, so tessdata/ supplies it.
#
# Download, on a connected machine (CTX = the build context folder):
#   mkdir -p $CTX/rpms $CTX/tessdata
#   docker run --rm --user 0 -v $CTX/rpms:/rpms registry1.dso.mil/ironbank/opensource/tesseract-ocr/tesseract:5.5.4 sh -c "dnf -y install --downloadonly --downloaddir=/rpms xz zstd make && chown -R $(id -u):$(id -g) /rpms"
#   curl -fL -o $CTX/tessdata/eng.traineddata https://github.com/tesseract-ocr/tessdata_fast/raw/4.1.0/eng.traineddata
#   curl -fL -o $CTX/tessdata/osd.traineddata https://github.com/tesseract-ocr/tessdata_fast/raw/4.1.0/osd.traineddata
# Expected sha256 of the language files as downloaded 2026-11-18:
#   7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2  eng.traineddata
#   9cf5d576fcc47564f11265841e5ca839001e7e6f38ff7f7aacf46d15a96b00ff  osd.traineddata
# Running dnf from this same image downloads exactly the RPMs it lacks
# (make-4.3-8.el9, xz-5.2.5-8.el9_9.1, zstd-1.5.5-1.el9; all Red Hat signed).
#
# Tested 2026-11-18 on registry1.dso.mil/ironbank/opensource/tesseract-ocr/tesseract:5.5.4.
FROM registry1.dso.mil/ironbank/opensource/tesseract-ocr/tesseract:5.5.4

USER 0
COPY rpms/ /tmp/rpms/
COPY tessdata/ /usr/local/share/tessdata/
RUN rpm -K /tmp/rpms/*.rpm \
 && rpm -Uvh /tmp/rpms/*.rpm \
 && rm -rf /tmp/rpms \
 && chmod 0644 /usr/local/share/tessdata/*.traineddata \
 && mkdir -p /opt/osii \
 && chown tess:tess /opt/osii

USER tess
WORKDIR /home/tess
