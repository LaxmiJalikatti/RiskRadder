
"""
file_reader.py
Reads PDF, DOCX, TXT and image files and returns their text as a plain string.
"""

import shutil
from pathlib import Path

import pdfplumber
from docx import Document

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp")
SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".txt") + IMAGE_EXTENSIONS

TESSERACT_PATHS = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
)


class FileReadError(Exception):
    """Raised when a file cannot be read."""


def read_txt(path):
    """Read a text file using common encodings."""
    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            with open(path, "r", encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue

    raise FileReadError("Could not decode the text file.")


def read_pdf(path):
    """Extract text from every page of a PDF."""
    try:
        pages = []

        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages.append(page_text)

    except Exception:
        raise FileReadError("Could not open the PDF file.")

    text = "\n".join(pages)

    if not text.strip():
        raise FileReadError(
            "No text found in this PDF. It may be a scanned document. "
            "Try saving its pages as images and using the Photo option."
        )

    return text


def read_docx(path):
    """Extract text from paragraphs and tables of a Word document."""
    try:
        document = Document(path)
    except Exception:
        raise FileReadError("Could not open the DOCX file.")

    parts = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    parts.append(cell.text)

    return "\n".join(parts)


def _find_tesseract():
    """Find the Tesseract executable."""
    on_path = shutil.which("tesseract")

    if on_path:
        return on_path

    for candidate in TESSERACT_PATHS:
        if Path(candidate).exists():
            return candidate

    return None


def read_image(path):
    """Extract text from photos and screenshots using optimized OCR."""
    try:
        import pytesseract
        from PIL import Image, ImageOps

    except ImportError:
        raise FileReadError(
            "Photo support needs pytesseract and pillow. "
            "Run: pip install pytesseract pillow"
        )

    tesseract = _find_tesseract()

    if tesseract is None:
        raise FileReadError(
            "Tesseract OCR is not installed, so photos cannot be read."
        )

    pytesseract.pytesseract.tesseract_cmd = tesseract

    try:
        with Image.open(path) as original:

            # Correct image orientation.
            image = ImageOps.exif_transpose(original)
            image = image.copy()

            # Reduce very large images to improve OCR speed.
            max_size = 1800
            image.thumbnail(
                (max_size, max_size),
                Image.Resampling.LANCZOS
            )

            # Enlarge small images slightly.
            if max(image.size) < 1000:
                factor = min(1.5, max_size / max(image.size))

                new_size = (
                    int(image.width * factor),
                    int(image.height * factor)
                )

                image = image.resize(
                    new_size,
                    Image.Resampling.LANCZOS
                )

            # Improve image contrast for OCR.
            image = ImageOps.grayscale(image)
            image = ImageOps.autocontrast(image)

            # Perform OCR with a 20-second timeout.
            text = pytesseract.image_to_string(
                image,
                lang="eng",
                config="--oem 1 --psm 6",
                timeout=90
            )

    except Exception as error:
        if isinstance(error, RuntimeError) and "timeout" in str(error).lower():
            raise FileReadError(
                "Image processing took too long. "
                "Please upload a smaller or clearer image."
            )

        raise FileReadError(
            "Could not read the image. "
            "Please try a clearer, smaller image."
        )

    if not text.strip():
        raise FileReadError(
            "No text was found in this image. "
            "Try a clearer, straighter and brighter photo."
        )

    return text


def read_file(path):
    """
    Read any supported file and return its text.
    Raises FileReadError if something goes wrong.
    """
    file_path = Path(path)

    if not file_path.exists():
        raise FileReadError("File not found.")

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise FileReadError(
            f"Unsupported file type '{extension}'. "
            "Please use PDF, DOCX, TXT or an image."
        )

    if extension == ".pdf":
        text = read_pdf(file_path)

    elif extension == ".docx":
        text = read_docx(file_path)

    elif extension in IMAGE_EXTENSIONS:
        text = read_image(file_path)

    else:
        text = read_txt(file_path)

    if not text.strip():
        raise FileReadError("The file is empty.")

    return text
