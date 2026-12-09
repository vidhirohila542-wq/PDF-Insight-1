# PDF Insight

A simple Flask web app that extracts selectable text from a PDF and displays an extractive summary and frequent keywords.

## Run locally
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Deploy on Render
- Runtime: Python 3
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

Note: scanned/image-only PDFs need OCR and are not supported in this version.
