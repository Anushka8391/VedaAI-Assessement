import base64
import io

import fitz


async def render_pages(content: bytes, filename: str) -> list[str]:
    if filename.lower().endswith(".pdf"):
        document = fitz.open(stream=content, filetype="pdf")
        return [_to_data_url(page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False).tobytes("png")) for page in document]
    mime = "image/png" if filename.lower().endswith(".png") else "image/jpeg"
    return [f"data:{mime};base64,{base64.b64encode(content).decode('ascii')}"]


def _to_data_url(content: bytes) -> str:
    return f"data:image/png;base64,{base64.b64encode(content).decode('ascii')}"
