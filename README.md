# Multi‑Language Card OCR Service (Offline)

This project provides a minimal example of how to build an offline card OCR service using the open‑source [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) framework.  The service can recognise text on identity cards, driver’s licences or membership cards in more than 80 languages and extract the text into a structured format.

## Features

1. **Language support:**  PaddleOCR includes pre‑trained models that handle over 80 languages.  You can specify the language code via an environment variable or configuration.
2. **Orientation classification:**  The OCR pipeline detects text regions, classifies the orientation of each region and recognises the text.  This improves accuracy for rotated or skewed cards.
3. **Lightweight vs server models:**  PaddleOCR offers lightweight models for edge devices and more accurate models for server deployment.  You can choose the model variant via configuration.
4. **Key‑value extraction:**  After recognising text, simple patterns are used to extract key fields such as name, ID number and expiry date.  You can customise the extraction logic to suit your card templates.
5. **Offline operation:**  All processing happens locally using open‑source models, so no external API calls are needed.  This improves privacy and reduces cost.

## Setup

1. **Clone this repository** and change into its directory.
2. **Create a virtual environment** (optional):

   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set configuration (optional):**

   You can customise the OCR model and language by setting environment variables:

   ```bash
   export OCR_LANGUAGE="en"      # change to 'ch', 'ar', etc. for other languages
   export OCR_MODEL_TYPE="light" # options: 'light' or 'server'
   ```

   By default, the service uses the English lightweight model.

5. **Run the server:**

   ```bash
   uvicorn main:app --reload
   ```

   Open a browser at `http://127.0.0.1:8000/` to upload card images and view the extracted text.

## Usage

On the main page you can upload an image of an ID card or licence.  Once you submit the image, the server runs PaddleOCR on the file and displays the recognised text in a textarea.  A simple key‑value extraction step tries to identify common fields such as the card holder’s name, ID number and expiry date.  You can adapt the `extract_fields()` function in `main.py` to handle your specific card layouts.

## Notes

* The default models used by PaddleOCR are around ~60 MB in size.  For the best accuracy, ensure your environment has enough resources to load the models.
* For true offline usage on resource‑constrained devices, consider using `paddleocr.ocr.PaddleOCR` with `rec=False` to perform detection only and run recognition in a second step with a smaller model.
* The key‑value extraction implemented here is simplistic and uses keyword matching.  For more complex layouts or languages, you may need to integrate PaddleOCR’s [PPStructure](https://github.com/PaddlePaddle/PaddleOCR/blob/release/2.7/ppstructure/README.md) module.
