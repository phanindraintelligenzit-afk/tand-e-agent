"""Expense Agent tools — OCR, image processing, etc."""

# In production: Tesseract wrapper, Llama Vision client, etc.


def run_tesseract_ocr(image_path: str) -> str:
    """Run Tesseract OCR on an image. Returns raw text."""
    # import pytesseract
    # from PIL import Image
    # img = Image.open(image_path)
    # return pytesseract.image_to_string(img)
    return ""


def call_llama_vision(image_path: str, prompt: str) -> dict:
    """Call Llama 3.2 Vision for structured receipt parsing."""
    # httpx.post(f"{settings.LLM_INFERENCE_URL}/chat/completions", ...)
    return {}