import os
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

import fitz  # PyMuPDF


@dataclass
class ParagraphImage:
    output_path: Path
    page_index: int
    block_index: int
    rect: fitz.Rect
    text_preview: str


def _sanitize_filename(name: str) -> str:
    return "".join(c if c.isalnum() or c in ("-", "_", ".") else "_" for c in name)


def _is_probable_header_footer(rect: fitz.Rect, page_rect: fitz.Rect, text_len: int, header_footer_ratio: float) -> bool:
    if text_len >= 50:
        return False
    y_center = (rect.y0 + rect.y1) / 2.0
    top_band = page_rect.y0 + page_rect.height * header_footer_ratio
    bottom_band = page_rect.y1 - page_rect.height * header_footer_ratio
    return y_center <= top_band or y_center >= bottom_band


def extract_paragraph_images(
    pdf_path: str | Path,
    output_dir: str | Path,
    dpi: int = 200,
    min_chars: int = 20,
    min_height_pt: float = 12.0,
    expand_pt: float = 2.0,
    ignore_headers_footers: bool = True,
    header_footer_ratio: float = 0.06,
) -> List[ParagraphImage]:
    """Extract paragraph-like blocks from a PDF page as images.

    Heuristic: use page.get_text("blocks", sort=True) which returns rectangular text blocks
    typically corresponding to paragraphs/columns/captions. Filter tiny/short blocks and optionally
    skip header/footer bands. Render each block to a PNG at the given DPI.
    """
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = fitz.open(pdf_path)
    scale = dpi / 72.0
    matrix = fitz.Matrix(scale, scale)
    saved: List[ParagraphImage] = []

    base_name = _sanitize_filename(pdf_path.stem)

    for page_index in range(doc.page_count):
        page = doc.load_page(page_index)
        page_rect = page.rect

        # blocks: (x0, y0, x1, y1, text, block_no)
        blocks: List[Tuple[float, float, float, float, str, int]] = page.get_text("blocks", sort=True)  # type: ignore

        block_counter = 0
        for (x0, y0, x1, y1, text, _block_no) in blocks:
            text_stripped = (text or "").strip()
            if len(text_stripped) < min_chars:
                continue

            rect = fitz.Rect(x0, y0, x1, y1)
            if rect.height < min_height_pt:
                continue

            if ignore_headers_footers and _is_probable_header_footer(rect, page_rect, len(text_stripped), header_footer_ratio):
                continue

            clip_rect = rect
            if expand_pt:
                # Expand but keep within page bounds
                clip_rect = fitz.Rect(
                    max(page_rect.x0, rect.x0 - expand_pt),
                    max(page_rect.y0, rect.y0 - expand_pt),
                    min(page_rect.x1, rect.x1 + expand_pt),
                    min(page_rect.y1, rect.y1 + expand_pt),
                )

            pix = page.get_pixmap(matrix=matrix, clip=clip_rect, alpha=False)

            block_counter += 1
            out_name = f"{base_name}_p{page_index+1:03d}_b{block_counter:03d}.png"
            out_path = output_dir / out_name
            pix.save(out_path.as_posix())

            saved.append(
                ParagraphImage(
                    output_path=out_path,
                    page_index=page_index,
                    block_index=block_counter,
                    rect=clip_rect,
                    text_preview=text_stripped[:80].replace("\n", " "),
                )
            )

    doc.close()
    return saved


