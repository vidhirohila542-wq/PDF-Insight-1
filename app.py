import os
from flask import Flask, render_template, request
import fitz
from collections import Counter
import re

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

STOPWORDS = set("""
a an the and or but if then than so because as at by for from in into of on onto to up
with is are was were be been being it its this that these those i you he she they we
them his her their our your not no do does did have has had can could should would will
may might must about after before between during through over under again further once
""".split())

def extract_text(file_storage):
    data = file_storage.read()
    document = fitz.open(stream=data, filetype="pdf")
    pages = [page.get_text("text") for page in document]
    return "\n".join(pages).strip()

def summarize(text, max_sentences=6):
    sentences = re.split(r'(?<=[.!?])\s+', re.sub(r'\s+', ' ', text))
    sentences = [s.strip() for s in sentences if len(s.strip()) > 35]
    if not sentences:
        return []
    words = re.findall(r"[A-Za-z][A-Za-z'-]+", text.lower())
    counts = Counter(w for w in words if w not in STOPWORDS and len(w) > 2)
    scored = []
    for i, sentence in enumerate(sentences):
        terms = re.findall(r"[A-Za-z][A-Za-z'-]+", sentence.lower())
        score = sum(counts.get(w, 0) for w in terms) / max(len(terms), 1)
        scored.append((score, i, sentence))
    chosen = sorted(sorted(scored, reverse=True)[:max_sentences], key=lambda x: x[1])
    return [s for _, _, s in chosen]

def keywords(text, limit=12):
    words = re.findall(r"[A-Za-z][A-Za-z'-]+", text.lower())
    counts = Counter(w for w in words if w not in STOPWORDS and len(w) > 3)
    return [word for word, _ in counts.most_common(limit)]

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    error = None
    if request.method == "POST":
        uploaded = request.files.get("pdf")
        if not uploaded or not uploaded.filename.lower().endswith(".pdf"):
            error = "Please choose a PDF file."
        else:
            try:
                text = extract_text(uploaded)
                if not text:
                    error = "No selectable text was found. Scanned PDFs are not supported yet."
                else:
                    result = {
                        "summary": summarize(text),
                        "keywords": keywords(text),
                        "pages_text": text[:1200]
                    }
            except Exception:
                error = "We couldn't read this PDF. Please try another valid PDF."
    return render_template("index.html", result=result, error=error)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
