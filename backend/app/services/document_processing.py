"""Upload checks and page rendering. Nothing here trusts the file name or browser MIME type."""

import base64
import struct
from dataclasses import dataclass

import pymupdf

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PAGES = 20
MAX_IMAGE_PIXELS = 40_000_000
MAX_RENDER_SIDE = 1600  # pixels


class InvalidUpload(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


@dataclass
class Document:
    content: bytes
    mime: str


def inspect_document(content: bytes, label: str) -> Document:
    if not content:
        raise InvalidUpload(f"The {label} is empty.")
    if len(content) > MAX_FILE_BYTES:
        raise InvalidUpload(f"The {label} is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB.", 413)

    # Identify the type from the first bytes of the file.
    if content.startswith(b"%PDF-"):
        mime = "application/pdf"
    elif content.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif content.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    else:
        raise InvalidUpload(f"The {label} must be a PDF, PNG or JPG file.", 415)

    if mime == "application/pdf":
        try:
            with pymupdf.open(stream=content, filetype="pdf") as pdf:
                if pdf.needs_pass:
                    raise InvalidUpload(f"The {label} is password protected.")
                pages = pdf.page_count
        except InvalidUpload:
            raise
        except Exception as error:
            raise InvalidUpload(f"The {label} could not be read as a PDF.") from error
        if pages == 0:
            raise InvalidUpload(f"The {label} has no pages.")
        if pages > MAX_PAGES:
            raise InvalidUpload(f"The {label} has more than {MAX_PAGES} pages.", 413)
    else:
        # Only the header is read, so a huge image is rejected before anything decodes it.
        size = _image_size(content, mime)
        if size is None or 0 in size:
            raise InvalidUpload(f"The {label} could not be read as an image.")
        if size[0] * size[1] > MAX_IMAGE_PIXELS:
            raise InvalidUpload(f"The {label} image dimensions are too large.", 413)

    return Document(content, mime)


def _image_size(content: bytes, mime: str) -> tuple[int, int] | None:
    """Width and height from the PNG or JPEG header, or None if the header is damaged."""
    if mime == "image/png":
        if content[12:16] != b"IHDR" or len(content) < 24:
            return None
        return struct.unpack(">II", content[16:24])

    # A JPEG is a list of segments: 0xFF, a marker byte, then a 2-byte length.
    position = 2
    while position + 9 <= len(content) and content[position] == 0xFF:
        marker = content[position + 1]
        if marker == 0xFF:  # padding
            position += 1
            continue
        # "Start of frame" markers hold the dimensions.
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", content[position + 5 : position + 9])
            return width, height
        position += 2 + int.from_bytes(content[position + 2 : position + 4], "big")
    return None


def render_pages(document: Document) -> list[str]:
    """Return one data URL per page, for showing the answer sheet in the browser."""
    if document.mime != "application/pdf":
        return [_data_url(document.content, document.mime)]

    pages = []
    with pymupdf.open(stream=document.content, filetype="pdf") as pdf:
        for page in pdf:
            # Cap the output size so an oversized page cannot use huge amounts of memory.
            scale = min(2.0, MAX_RENDER_SIDE / max(page.rect.width, page.rect.height, 1))
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
            pages.append(_data_url(pixmap.tobytes("jpg", jpg_quality=80), "image/jpeg"))
    return pages


def _data_url(content: bytes, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(content).decode('ascii')}"
