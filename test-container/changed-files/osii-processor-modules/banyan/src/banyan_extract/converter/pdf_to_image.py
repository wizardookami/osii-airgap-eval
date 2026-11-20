import os

import pymupdf

from PIL import Image

# Test change: render resolution is configurable (BANYAN_PDF_DPI, default 200) and pages are produced
# one at a time, so a long book is not held in memory as full-resolution images all at once.
DEFAULT_DPI = int(os.environ.get("BANYAN_PDF_DPI", "200"))


def convert_pdf_to_images(file_path, dpi=None):
    """
    Converts pdf to images, one page at a time
    Args:
        file_path (str): The path to the PDF file.
    Return:
        iterator of PIL images
    """
    with pymupdf.open(file_path) as pdf_file:
        for page in pdf_file:
            yield page.get_pixmap(dpi=dpi or DEFAULT_DPI).pil_image()

def convert_bytes_to_images(byte_stream, dpi=None):
    """
    Converts pdf byte stream to images, one page at a time
    Args:
        byte_stream (BytesIO): The byte-stream from the pdf
    Return:
        iterator of PIL images
    """
    with pymupdf.open("pdf", byte_stream) as pdf_file:
        for page in pdf_file:
            yield page.get_pixmap(dpi=dpi or DEFAULT_DPI).pil_image()
