"""
main.py
-------

FastAPI application for the Multi‑Language Card OCR Service.  It exposes a
simple web interface where users can upload images of ID cards, driver’s
licenses or membership cards.  The server uses PaddleOCR to detect and
recognise text in the uploaded image and attempts to extract key fields
(such as name, ID number and expiry date).  All processing is done locally
using open‑source models, so no external API calls are required.

Ensure you have installed the dependencies listed in `requirements.txt` and
downloaded the required PaddleOCR models.  See README.md for more details.
"""

import os
import re
from typing import Dict, List

from fastapi import FastAPI, File, UploadFile, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from paddleocr import PaddleOCR  # type: ignore
from PIL import Image

# Configuration via environment variables
OCR_LANGUAGE = os.getenv("OCR_LANGUAGE", "en")
OCR_MODEL_TYPE = os.getenv("OCR_MODEL_TYPE", "light")  # 'light' or 'server'

app = FastAPI(title="Multi‑Language Card OCR Service")
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))

# Initialise OCR model (this will download weights on first run if not present)
ocr = PaddleOCR(use_angle_cls=True, lang=OCR_LANGUAGE)


def extract_fields(lines: List[str]) -> Dict[str, str]:
    """Attempt to extract common fields from a list of recognised text lines.

    The extraction logic is heuristic and may need adjustment for specific card
    layouts.  It returns a dictionary with keys 'name', 'id_number', and
    'expiry'.  Missing fields are returned as empty strings.
    """
    fields: Dict[str, str] = {"name": "", "id_number": "", "expiry": ""}
    # Join lines into a single string for pattern matching
    all_text = " \n ".join(lines)
    # ID number: look for sequences of digits and letters separated by spaces or hyphens
    id_match = re.search(r"[A-Za-z0-9]{4,}[\s-]?[A-Za-z0-9]{4,}[\s-]?[A-Za-z0-9]{4,}", all_text)
    if id_match:
        fields["id_number"] = id_match.group(0).strip()
    # Expiry date: look for date patterns like 2025/12/31 or 31-12-2025
    expiry_match = re.search(r"\b(\d{4}[/-]\d{2}[/-]\d{2}|\d{2}[/-]\d{2}[/-]\d{4})\b", all_text)
    if expiry_match:
        fields["expiry"] = expiry_match.group(0)
    # Name: look for a line that starts with 'Name' or similar labels
    for line in lines:
        lower = line.lower()
        if lower.startswith("name"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                fields["name"] = parts[1].strip()
            break
    return fields


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Render the upload form."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/upload", response_class=HTMLResponse)
async def upload_card(request: Request, file: UploadFile = File(...)):
    """
    Handle uploaded card image: save to a temporary file, run PaddleOCR
    detection and recognition, extract fields, and display the results.
    """
    if not file:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": "No file uploaded."},
        )
    # Save the uploaded image to a temporary file
    tmp_dir = os.path.join(os.path.dirname(__file__), "tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    tmp_path = os.path.join(tmp_dir, file.filename)
    contents = await file.read()
    with open(tmp_path, "wb") as f:
        f.write(contents)
    # Run OCR on the image
    result = ocr.ocr(tmp_path, cls=True)
    # Collect recognised text lines
    lines: List[str] = []
    for page in result:
        for box in page:
            text = box[1][0]
            lines.append(text)
    # Extract key fields
    fields = extract_fields(lines)
    # Remove temporary file
    os.remove(tmp_path)
    # Prepare data for template
    return templates.TemplateResponse(
        "result.html",
        {
            "request": request,
            "lines": lines,
            "fields": fields,
            "filename": file.filename,
        },
    )